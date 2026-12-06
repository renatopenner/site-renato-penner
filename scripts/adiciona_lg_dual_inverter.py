"""Adiciona o Ar Condicionado Split 12000 BTUs LG Dual Inverter Compact + IA Frio ao site loja.pennertech.com.br."""
import json
import os
import re
from PIL import Image

BASE = r"C:\Users\renat\.gemini\antigravity\scratch\site-renato-penner"
FOTO_ORIG = r"C:\Users\renat\.gemini\antigravity\brain\8b1802a8-ae85-40a3-9894-36af69103803\split_ac_unit_and_remote_1796526732327.jpg"
SLUG = "ar-condicionado-lg-dual-inverter-12000-btu"
DATA = "06/12/2026"
DATA_ISO = "2026-12-06"
MARCA_W, MARCA_H = 1120, 840

PRODUTO = {
    "slug": SLUG,
    "titulo_card": "Ar Condicionado LG Dual Inverter Compact+IA 12.000 BTUs Frio (220V)",
    "h1": "Ar Condicionado Split 12000 BTUs LG Dual Inverter Compact + IA Frio S3NQ12JAQAC.EB2GAM1 - 220V",
    "meta_desc": "Ar Condicionado Split 12.000 BTUs LG Dual Inverter Compact + IA Frio (S3NQ12JAQAC.EB2GAM1, 220V, Gás R-32). Inteligência Artificial, tecnologia DUAL Inverter e refrigeração até 30% mais rápida.",
    "cat_badge": "Testado na Penner Tech · DUAL Inverter + IA · Gás R-32",
    "cat_css": "casa",
    "categoria_nome": "Casa e áudio",
    "sub": "12.000 BTUs · Split Frio · Gás R-32 · Compact+IA · Controle Remoto · 220V",
    "resumo": "Ar-condicionado Split 12.000 BTUs LG Dual Inverter Compact + IA Frio (S3NQ12JAQAC.EB2GAM1, 220V) com gás refrigerante R-32, Inteligência Artificial que ajusta a climatização automaticamente e refrigeração até 30% mais rápida.",
    "link": "https://meli.la/1czKnWX",
    "preco_de": "",
    "preco_por": "Confira no Mercado Livre",
    "preco_cartao": "",
    "desconto": "",
    "porque": "No nosso teste real de consumo em casa (24°C das 22h às 06h, comparando modelos de 12.000 BTUs com medidores reais), o LG Dual Inverter consumiu 1,57 kWh em uma noite (contra 4,27 kWh do concorrente) e 17,76 kWh no mês inteiro (contra 53,43 kWh) — cerca de 66,8% de economia. Essa versão Compact + IA com gás R-32 une a estabilidade e o silêncio da tecnologia DUAL Inverter com Inteligência Artificial que aprende o uso do ambiente e refrigeração até 30% mais rápida.",
    "destaques": [
        ("AI — Inteligência Artificial", "Analisa as condições de uso e ajusta automaticamente o funcionamento para manter a temperatura adequada de forma prática"),
        ("Tecnologia Exclusiva DUAL Inverter", "Proporciona maior estabilidade na climatização, reduz oscilações de temperatura e oferece funcionamento mais silencioso e eficiente"),
        ("Refrigeração até 30% mais rápida", "Atinge a temperatura desejada em menos tempo nos dias de calor intenso"),
        ("Gás Refrigerante R-32", "Fluido moderno com maior eficiência térmica para climatização residencial ou comercial"),
        ("Design Compact+IA", "Estrutura compacta em acabamento branco que facilita a integração em diferentes estilos de ambientes"),
        ("Controle Remoto Incluso", "Acompanha controle remoto para ajuste completo de modos e temperatura"),
    ],
    "ficha": [
        "Marca: LG · Modelo: Compact+IA R32 (S3NQ12JAQAC.EB2GAM1)",
        "Tipo de ar-condicionado: Split (Ciclo Frio)",
        "Capacidade de refrigeração: 12.000 BTU",
        "Tipo de gás refrigerante: R-32",
        "Alimentação / Voltagem: Corrente elétrica · 220V",
        "Cor: Branco",
        "Acessórios inclusos: Controle remoto (Sim)",
    ],
    "pros": [
        "Tecnologia DUAL Inverter com alta estabilidade térmica, baixo ruído e excelente eficiência energética",
        "Inteligência Artificial (AI) integrada para ajuste automático conforme as condições de uso",
        "Refrigeração até 30% mais rápida com gás refrigerante R-32",
        "Design compacto na cor branca, fácil de integrar em quartos, salas e escritórios",
    ],
    "contras": [
        "Atenção à voltagem: este modelo específico é 220V",
        "Ciclo Frio (não possui função Quente/Reverso)",
    ],
    "para_quem": "Quem busca um ar-condicionado Split de 12.000 BTUs silencioso, econômico no uso contínuo (especialmente à noite) e com refrigeração rápida para quartos, salas ou escritórios em rede 220V.",
}


def prepara_imagem():
    im = Image.open(FOTO_ORIG).convert("RGB")
    canvas = Image.new("RGB", (MARCA_W, MARCA_H), (255, 255, 255))
    pad = 24
    max_w = MARCA_W - 2 * pad
    max_h = MARCA_H - 2 * pad
    scale = min(max_w / im.width, max_h / im.height)
    nw = int(round(im.width * scale))
    nh = int(round(im.height * scale))
    im_res = im.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas.paste(im_res, ((MARCA_W - nw) // 2, (MARCA_H - nh) // 2))

    jpg_path = os.path.join(BASE, "img", f"{SLUG}.jpg")
    webp_path = os.path.join(BASE, "img", f"{SLUG}.webp")
    canvas.save(jpg_path, "JPEG", quality=88, optimize=True)
    canvas.save(webp_path, "WEBP", quality=85, method=6)
    print("Imagens geradas:", jpg_path, os.path.getsize(jpg_path), "|", webp_path, os.path.getsize(webp_path))


def bloco_preco(p):
    return (
        '<div class="preco">'
        f'<span class="por">{p["preco_por"]}</span>'
        f'<small>oferta verificada em {DATA} · 220V · Gás R-32</small>'
        '</div>'
    )


def gera_card(p):
    busca = re.sub(r"[^a-z0-9 ]", " ", (p["titulo_card"] + " " + p["sub"] + " " + p["slug"] + " ar condicionado lg dual inverter 12000 btu r32").lower())
    busca = re.sub(r"\s+", " ", busca).strip()
    return f'''<article class="card" data-cat="{p['cat_css']}" data-busca="{busca}">
      <div class="thumbwrap"><a class="thumb" href="{p['link']}" target="_blank" rel="sponsored nofollow noopener"><span class="badge">DUAL Inverter · 12.000 BTU</span><picture><source srcset="img/{p['slug']}.webp" type="image/webp"><img width="1120" height="840" src="img/{p['slug']}.jpg" alt="{p['titulo_card']}" loading="lazy"></picture></a></div>
      <div class="body">
        <span class="cat">{p['categoria_nome']}</span>
        <h3><a href="p/{p['slug']}.html" style="color:inherit">{p['titulo_card']}</a></h3>
        <span class="sub">{p['sub']}</span>
        <p class="resumo">{p['resumo']}</p>
        {bloco_preco(p)}
        <div class="btns">
          <a class="btn" href="{p['link']}" target="_blank" rel="sponsored nofollow noopener">Ver oferta →</a><a class="btn ghost" href="p/{p['slug']}.html">Detalhes</a>
        </div>
      </div>
    </article>'''


def gera_pagina(p, template):
    ini = template.index('<main class="wrap">')
    fim = template.index('</main>') + len('</main>')
    cabeca = template[:ini]
    cauda = template[fim:]

    cabeca = re.sub(r"<title>.*?</title>", f"<title>{p['titulo_card']} — Penner Tech</title>", cabeca, flags=re.S)
    cabeca = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{p["meta_desc"]}"', cabeca)
    cabeca = re.sub(r'<link rel="canonical" href="[^"]*"', f'<link rel="canonical" href="https://loja.pennertech.com.br/p/{p["slug"]}.html"', cabeca)
    cabeca = re.sub(r'<meta property="og:title"[^>]*>', f'<meta property="og:title" content="{p["titulo_card"]} — Penner Tech">', cabeca)
    cabeca = re.sub(r'<meta property="og:description" content="[^"]*"', f'<meta property="og:description" content="{p["meta_desc"]}"', cabeca)
    cabeca = re.sub(r'<meta property="og:url" content="[^"]*"', f'<meta property="og:url" content="https://loja.pennertech.com.br/p/{p["slug"]}.html"', cabeca)
    cabeca = re.sub(r'<meta name="twitter:title" content="[^"]*"', f'<meta name="twitter:title" content="{p["titulo_card"]} — Penner Tech">', cabeca)
    cabeca = re.sub(r'<meta name="twitter:description" content="[^"]*"', f'<meta name="twitter:description" content="{p["meta_desc"]}"', cabeca)
    cabeca = re.sub(r'<meta name="build" content="[^"]*">', f'<meta name="build" content="{DATA_ISO} 00:12">', cabeca)

    cabeca = cabeca.replace('class="link on"', 'class="link "')
    cabeca = cabeca.replace(f'class="link " href="../{p["cat_css"]}.html"', f'class="link on" href="../{p["cat_css"]}.html"')

    destaques = "".join(f'<li class="dt"><strong>{t}:</strong> {d}</li>' for t, d in p["destaques"])
    ficha = "".join(f'<li class="dt">{x}</li>' for x in p["ficha"])
    pros = "".join(f'<li class="ok">{x}</li>' for x in p["pros"])
    contras = "".join(f'<li class="no">{x}</li>' for x in p["contras"])

    bc = json.dumps({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": "https://loja.pennertech.com.br/"},
            {"@type": "ListItem", "position": 2, "name": p["categoria_nome"], "item": f"https://loja.pennertech.com.br/{p['cat_css']}.html"},
            {"@type": "ListItem", "position": 3, "name": p["h1"], "item": f"https://loja.pennertech.com.br/p/{p['slug']}.html"},
        ],
    }, ensure_ascii=False)

    corpo = f'''<main class="wrap">
  <div class="migalha"><a href="../index.html">Início</a> /
    <a href="../{p['cat_css']}.html">{p['categoria_nome']}</a> / {p['titulo_card']}</div>
  <section class="prod">
    <div class="foto"><a href="{p['link']}" target="_blank" rel="sponsored nofollow noopener" title="Ver oferta no Mercado Livre"><picture><source srcset="../img/{p['slug']}.webp" type="image/webp"><img width="1120" height="840" fetchpriority="high" src="../img/{p['slug']}.jpg" alt="{p['titulo_card']}"></picture></a></div>
    <div>
      <span class="cat" style="color:var(--acento);font-size:11px;font-weight:800;letter-spacing:.1em">{p['cat_badge']}</span>
      <h1>{p['h1']}</h1>
      <div class="pmeta">{p['sub']}</div>
      {bloco_preco(p)}
      <div class="btns" style="margin-top:18px">
        <a class="btn" href="{p['link']}" target="_blank" rel="sponsored nofollow noopener">Ver oferta no Mercado Livre →</a>
      </div>
      <div class="box"><h2>Por que eu recomendo</h2><p style="color:var(--texto-corpo);font-size:14.5px">{p['porque']}</p></div>
      <div class="box"><h2>Destaques e Funções</h2><ul>{destaques}</ul></div>
      <div class="box"><h2>Ficha Técnica e Conteúdo</h2><ul>{ficha}</ul></div>
      <div class="box"><h2>Prós</h2><ul>{pros}</ul><h2 style="margin-top:14px">Contras</h2><ul>{contras}</ul></div>
      <div class="box"><h2>Para quem serve</h2><p style="color:var(--texto-corpo);font-size:14.5px">{p['para_quem']}</p></div>
    </div>
  </section>

<script type="application/ld+json">{bc}</script>
</main>'''

    ld = (
        '<script type="application/ld+json">'
        + json.dumps({
            "@context": "https://schema.org",
            "@type": "Product",
            "name": p["titulo_card"],
            "description": p["meta_desc"],
            "brand": {"@type": "Brand", "name": "LG"},
            "offers": {
                "@type": "Offer",
                "url": p["link"],
                "priceCurrency": "BRL",
                "availability": "https://schema.org/InStock",
                "itemCondition": "https://schema.org/NewCondition",
            },
            "url": f"https://loja.pennertech.com.br/p/{p['slug']}.html",
            "image": f"https://loja.pennertech.com.br/img/{p['slug']}.jpg",
        }, ensure_ascii=False)
        + "</script>"
    )
    cauda = re.sub(r'<script type="application/ld\+json">.*?</script>', ld, cauda, count=1, flags=re.S)
    return cabeca + corpo + cauda


def main():
    p = PRODUTO
    prepara_imagem()

    template_path = os.path.join(BASE, "p", "robo-aspirador-redroad-r11.html")
    with open(template_path, encoding="utf-8") as f:
        template = f.read()

    page_html = gera_pagina(p, template)
    page_path = os.path.join(BASE, "p", f"{SLUG}.html")
    with open(page_path, "w", encoding="utf-8") as f:
        f.write(page_html)
    print("Página criada:", page_path)

    caminho_json = os.path.join(BASE, "dados", "produtos.json")
    with open(caminho_json, encoding="utf-8") as f:
        dados = json.load(f)
    if not any(x.get("slug") == SLUG for x in dados):
        dados.append({
            "slug": SLUG,
            "title": p["titulo_card"],
            "file": f"{SLUG}.html",
            "cat": p["cat_badge"],
            "link": p["link"],
            "preco_de": p["preco_de"],
            "preco_por": p["preco_por"],
            "preco_cartao": p["preco_cartao"],
            "cupom": "",
            "ultima_conferencia": DATA,
        })
        with open(caminho_json, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)
        print("produtos.json atualizado com", SLUG)

    card_html = gera_card(p)
    for nome in ["index.html", "casa.html", "promocoes.html"]:
        caminho = os.path.join(BASE, nome)
        with open(caminho, encoding="utf-8") as f:
            content = f.read()
        if f"p/{SLUG}.html" in content:
            print(f"Card já existe em {nome}")
            continue
        pos = content.find('<article class="card"')
        if pos < 0:
            raise RuntimeError(f"Não achou card em {nome}")
        pos = content.rfind("\n", 0, pos) + 1
        content = content[:pos] + "    " + card_html + "\n" + content[pos:]
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Card inserido em {nome}")

    sm_path = os.path.join(BASE, "sitemap.xml")
    with open(sm_path, encoding="utf-8") as f:
        sm_content = f.read()
    if f"{SLUG}.html" not in sm_content:
        item = f"  <url><loc>https://loja.pennertech.com.br/p/{SLUG}.html</loc><lastmod>{DATA_ISO}</lastmod></url>\n"
        sm_content = sm_content.replace("</urlset>", item + "</urlset>")
        with open(sm_path, "w", encoding="utf-8") as f:
            f.write(sm_content)
        print("sitemap.xml atualizado")


if __name__ == "__main__":
    main()
