#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Histórico de preços da loja Penner Tech.

Guarda uma foto por dia do preço de CADA produto do catálogo e gera um
agregado leve para o site (dados/historico.json) usado pela interface.

Arquivos:
  dados/historico_precos.jsonl  -> uma linha JSON por (produto, dia)
  dados/historico.json          -> agregado por slug (mín/máx/atual + série)

Uso:
  python scripts/historico_precos.py --backfill   # reconstrói do git (1x / quando quiser)
  python scripts/historico_precos.py --registrar  # grava a foto de hoje
  python scripts/historico_precos.py --gerar      # atualiza dados/historico.json
  python scripts/historico_precos.py --status     # resumo rápido
"""

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime

REPO_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DADOS_DIR = os.path.join(REPO_DIR, "dados")
CATALOGO_PATH = os.path.join(DADOS_DIR, "produtos.json")
HIST_PATH = os.path.join(DADOS_DIR, "historico_precos.jsonl")
AGG_PATH = os.path.join(DADOS_DIR, "historico.json")

FONTE_GIT = "backfill-git"
FONTE_MOTOR = "conferencia-diaria"


def hoje_iso():
    return datetime.now().strftime("%Y-%m-%d")


def numero(texto):
    """'R$ 1.605,18' -> 1605.18 ; 'Confira no site' -> None"""
    if not texto:
        return None
    t = str(texto)
    if re.search(r"confira|indispon|esgotad", t, re.I):
        return None
    m = re.search(r"(\d{1,3}(?:\.\d{3})*,\d{2}|\d+,\d{2}|\d+\.\d{2})", t)
    if not m:
        return None
    bruto = m.group(1)
    if "," in bruto:
        bruto = bruto.replace(".", "").replace(",", ".")
    try:
        valor = float(bruto)
    except ValueError:
        return None
    return valor if valor > 0 else None


def limpar_campo(texto):
    return (texto or "").strip()


# ---------------------------------------------------------------- persistência

def carregar_jsonl():
    """dict[(slug, data)] -> registro"""
    regs = {}
    if not os.path.exists(HIST_PATH):
        return regs
    with open(HIST_PATH, "r", encoding="utf-8", errors="replace") as f:
        for linha in f:
            linha = linha.strip()
            if not linha:
                continue
            try:
                r = json.loads(linha)
            except json.JSONDecodeError:
                continue
            slug, data = r.get("slug"), r.get("data")
            if slug and data:
                regs[(slug, data)] = r
    return regs


def salvar_jsonl(regs):
    itens = sorted(regs.values(), key=lambda r: (r["data"], r["slug"]))
    tmp = HIST_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        for r in itens:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    os.replace(tmp, HIST_PATH)
    return len(itens)


def montar_registro(slug, data, prod, origem):
    de = limpar_campo(prod.get("preco_de"))
    por = limpar_campo(prod.get("preco_por"))
    return {
        "slug": slug,
        "data": data,
        "de": de,
        "por": por,
        "cartao": limpar_campo(prod.get("preco_cartao")),
        "cupom": limpar_campo(prod.get("cupom")),
        "por_num": numero(por),
        "de_num": numero(de),
        "origem": origem,
    }


def carregar_catalogo():
    if not os.path.exists(CATALOGO_PATH):
        return []
    with open(CATALOGO_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def registrar_catalogo(regs, catalog, data, origem):
    novos = 0
    for prod in catalog:
        slug = prod.get("slug")
        if not slug:
            continue
        reg = montar_registro(slug, data, prod, origem)
        atual = regs.get((slug, data))
        # não deixa um registro sem preço sobrescrever um com preço no mesmo dia
        if atual and atual.get("por_num") and not reg.get("por_num"):
            continue
        if atual != reg:
            regs[(slug, data)] = reg
            novos += 1
    return novos


# ------------------------------------------------------------------ backfill

def commits_do_catalogo():
    res = subprocess.run(
        ["git", "log", "--reverse", "--format=%H%x1f%ad", "--date=short", "--", "dados/produtos.json"],
        cwd=REPO_DIR, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    saida = []
    for linha in (res.stdout or "").splitlines():
        if "\x1f" not in linha:
            continue
        sha, data = linha.split("\x1f", 1)
        saida.append((sha.strip(), data.strip()))
    return saida


def backfill(verbose=True):
    """Reconstrói o histórico a partir de todas as versões versionadas do catálogo."""
    regs = carregar_jsonl()
    antes = len(regs)
    dias = {}
    for sha, data in commits_do_catalogo():
        res = subprocess.run(
            ["git", "show", f"{sha}:dados/produtos.json"],
            cwd=REPO_DIR, capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        if res.returncode != 0:
            continue
        try:
            catalog = json.loads(res.stdout)
        except json.JSONDecodeError:
            continue
        registrar_catalogo(regs, catalog, data, FONTE_GIT)
        dias[data] = dias.get(data, 0) + 1
    total = salvar_jsonl(regs)
    if verbose:
        print(f"Backfill: {len(dias)} dias de catálogo lidos, {len(regs) - antes} registros novos, {total} no arquivo.")
    return total


# ------------------------------------------------------------------ agregado

def gerar_agregado():
    regs = carregar_jsonl()
    catalog = {p.get("slug"): p for p in carregar_catalogo()}
    series = {}
    for (slug, data), r in regs.items():
        por = r.get("por_num")
        if por is None:
            por = numero(r.get("por"))
        de = r.get("de_num")
        if de is None:
            de = numero(r.get("de"))
        if por is None and de is None:
            continue
        series.setdefault(slug, []).append([data, por, de])

    produtos = {}
    for slug, pontos in series.items():
        info = catalog.get(slug, {})
        if not info:
            continue  # produto que saiu do catálogo não entra na vitrine
        pontos.sort(key=lambda p: p[0])
        # deduplica por dia (mantém o último registro do dia)
        por_dia = {}
        for data, por, de in pontos:
            por_dia[data] = [data, por, de]
        pontos = [por_dia[d] for d in sorted(por_dia)]

        precos = [(p[0], p[1]) for p in pontos if p[1] is not None]
        if not precos:
            continue
        atual = precos[-1]
        minimo = min(precos, key=lambda p: p[1])
        maximo = max(precos, key=lambda p: p[1])
        titulo = info.get("title") or slug
        loja = (info.get("cat") or "").split("·")[0].strip()
        img = ""
        for ext in ("webp", "png", "jpg"):
            if os.path.exists(os.path.join(REPO_DIR, "img", f"{slug}.{ext}")):
                img = f"img/{slug}.{ext}"
                break
        primeiro = precos[0]
        variacao = None
        if primeiro[1]:
            variacao = round((atual[1] - primeiro[1]) / primeiro[1] * 100, 1)
        produtos[slug] = {
            "t": titulo,
            "loja": loja,
            "img": img,
            "url": f"p/{slug}.html",
            "link": info.get("link", ""),
            "atual": atual[1],
            "data": atual[0],
            "de": (pontos[-1][2] if pontos else None),
            "min": minimo[1],
            "min_data": minimo[0],
            "max": maximo[1],
            "max_data": maximo[0],
            "var": variacao,
            "n": len(precos),
            "pontos": pontos,
        }

    # Produtos do catálogo que ainda não têm leitura numérica (ex.: "confira no site")
    for slug, info in catalog.items():
        if slug in produtos:
            continue
        img = ""
        for ext in ("webp", "png", "jpg"):
            if os.path.exists(os.path.join(REPO_DIR, "img", f"{slug}.{ext}")):
                img = f"img/{slug}.{ext}"
                break
        produtos[slug] = {
            "t": info.get("title") or slug,
            "loja": (info.get("cat") or "").split("·")[0].strip(),
            "img": img,
            "url": f"p/{info.get('file') or slug + '.html'}",
            "link": info.get("link", ""),
            "atual": None, "data": None, "de": None,
            "min": None, "min_data": None, "max": None, "max_data": None,
            "var": None, "n": 0, "pontos": [],
        }

    todas_datas = sorted({p[0] for s in series.values() for p in s})
    agg = {
        "atualizado": hoje_iso(),
        "primeira_leitura": todas_datas[0] if todas_datas else None,
        "dias": len(todas_datas),
        "produtos": dict(sorted(produtos.items(), key=lambda kv: kv[1]["t"].lower())),
    }
    with open(AGG_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(agg, f, ensure_ascii=False, separators=(",", ":"))
    return agg


def main():
    ap = argparse.ArgumentParser(description="Histórico de preços Penner Tech")
    ap.add_argument("--backfill", action="store_true", help="reconstrói o histórico a partir do git")
    ap.add_argument("--registrar", action="store_true", help="grava a foto de hoje do catálogo")
    ap.add_argument("--gerar", action="store_true", help="gera dados/historico.json")
    ap.add_argument("--status", action="store_true", help="resumo do histórico")
    args = ap.parse_args()

    if not any([args.backfill, args.registrar, args.gerar, args.status]):
        ap.print_help()
        return 0

    if args.backfill:
        backfill()

    if args.registrar:
        regs = carregar_jsonl()
        catalog = carregar_catalogo()
        novos = registrar_catalogo(regs, catalog, hoje_iso(), FONTE_MOTOR)
        total = salvar_jsonl(regs)
        print(f"Foto de {hoje_iso()}: {novos} registros atualizados, {len(catalog)} produtos, {total} linhas no histórico.")

    if args.gerar:
        agg = gerar_agregado()
        print(f"Agregado gerado: {len(agg['produtos'])} produtos, {agg['dias']} dias, desde {agg['primeira_leitura']}.")

    if args.status:
        regs = carregar_jsonl()
        if not regs:
            print("Histórico vazio.")
            return 0
        por_slug = {}
        for (slug, data) in regs:
            por_slug.setdefault(slug, []).append(data)
        dias = sorted({d for (_, d) in regs})
        print(f"Registros: {len(regs)} | produtos: {len(por_slug)} | dias: {len(dias)} ({dias[0]} a {dias[-1]})")
        for slug in sorted(por_slug, key=lambda s: -len(por_slug[s]))[:5]:
            print(f"  {slug}: {len(por_slug[slug])} dias")
    return 0


if __name__ == "__main__":
    sys.exit(main())
