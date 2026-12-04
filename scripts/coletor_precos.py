#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Coletor de preços reais das lojas (Mercado Livre, Amazon, etc.) — Penner Tech.
Usado por scripts/motor_precos.py para atualizar dados/produtos.json antes de
gerar os HTMLs e registrar o histórico diário.
"""

import html as html_lib
import json
import os
import re
import time
import urllib.parse

try:
    from curl_cffi import requests as curl_requests
except ImportError:
    curl_requests = None

try:
    from lxml import html as lxml_html
except ImportError:
    lxml_html = None

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    sync_playwright = None


def parse_brl(texto):
    """Converte 'R$ 1.605,18' ou '1605.18' em float > 0, ou None."""
    if not texto:
        return None
    t = str(texto).strip()
    if re.search(r"confira|indispon|esgotad", t, re.I):
        return None
    m = re.search(r"(\d{1,3}(?:\.\d{3})*,\d{2}|\d+,\d{2}|\d+\.\d{2})", t)
    if not m:
        return None
    bruto = m.group(1)
    if "," in bruto:
        bruto = bruto.replace(".", "").replace(",", ".")
    try:
        v = float(bruto)
        return v if v > 0 else None
    except ValueError:
        return None


def formatar_brl(valor):
    """Formata float 1605.18 -> 'R$ 1.605,18'."""
    if valor is None or valor <= 0:
        return ""
    s = f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {s}"


def desempacotar_url(url):
    """Extrai a URL real de links de afiliado Awin (parâmetro ued=)."""
    u = html_lib.unescape((url or "").strip())
    if "awin1.com" in u and "ued=" in u:
        qs = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
        if qs.get("ued"):
            return qs["ued"][0]
    return u


def classificar_url(url):
    u = desempacotar_url(url).lower()
    if not u or "wa.me" in u or "whatsapp.com" in u:
        return "skip"
    if "mercadolivre.com" in u or "meli.la" in u:
        return "ml"
    if "amazon." in u or ".amazon" in u or "amzn." in u:
        return "amazon"
    return "web"


# ---------------------------------------------------------------------- Amazon

def buscar_preco_amazon(url):
    if curl_requests is None:
        return None
    try:
        r = curl_requests.get(url, impersonate="chrome131", timeout=20)
        if r.status_code >= 400 or len(r.text) < 10000:
            return None
        texto = r.text
    except Exception:
        return None

    por_val = None
    de_val = None

    if lxml_html is not None:
        try:
            doc = lxml_html.fromstring(texto)
            boxes = doc.xpath(
                '//*[@id="corePriceDisplay_desktop_feature_div"]'
                ' | //*[@id="corePrice_feature_div"]'
                ' | //*[@id="apex_desktop"]'
            )
            for box in boxes:
                # Verifica indisponibilidade
                if box.xpath('.//*[contains(text(), "Não disponível") or contains(text(), "Indisponível")]'):
                    continue
                off = box.xpath('.//*[contains(@class,"priceToPay")]//*[contains(@class,"a-offscreen")]/text()')
                if off:
                    por_val = parse_brl(off[0])
                if not por_val:
                    w = box.xpath('.//*[contains(@class,"priceToPay")]//*[contains(@class,"a-price-whole")]/text()')
                    f = box.xpath('.//*[contains(@class,"priceToPay")]//*[contains(@class,"a-price-fraction")]/text()')
                    if w:
                        w_limpo = re.sub(r"[^\d]", "", w[0])
                        f_limpo = re.sub(r"[^\d]", "", f[0]) if f else "00"
                        if w_limpo:
                            por_val = parse_brl(f"{w_limpo},{f_limpo}")
                de_off = box.xpath('.//*[contains(@class,"basisPrice")]//*[contains(@class,"a-offscreen")]/text()')
                if de_off:
                    de_val = parse_brl(de_off[0])
                if por_val:
                    break
        except Exception:
            pass

    if not por_val:
        m = re.search(
            r'priceToPay.*?a-price-whole[^>]*>([^<]+)<.*?a-price-fraction[^>]*>([^<]+)<',
            texto,
            re.S,
        )
        if m:
            w_limpo = re.sub(r"[^\d]", "", m.group(1))
            f_limpo = re.sub(r"[^\d]", "", m.group(2))
            if w_limpo:
                por_val = parse_brl(f"{w_limpo},{f_limpo}")

    if not por_val:
        return None

    return {
        "preco_por": formatar_brl(por_val),
        "preco_de": formatar_brl(de_val) if (de_val and de_val > por_val) else "",
        "preco_cartao": "",
    }


# --------------------------------------------------------------- Playwright

def _perfil_chrome():
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    p = os.path.join(base, "pennertech_precos_profile")
    os.makedirs(p, exist_ok=True)
    return p


class ColetorPlaywright:
    """Sessão única de Chrome real (fora da tela) para Mercado Livre e afins."""

    def __init__(self):
        self._pw = None
        self._ctx = None
        self._page = None

    def __enter__(self):
        if sync_playwright is None:
            return self
        self._pw = sync_playwright().start()
        args = [
            "--disable-blink-features=AutomationControlled",
            "--window-position=-2400,-2400",
        ]
        try:
            self._ctx = self._pw.chromium.launch_persistent_context(
                _perfil_chrome(),
                channel="chrome",
                headless=False,
                args=args,
            )
        except Exception:
            self._ctx = self._pw.chromium.launch_persistent_context(
                _perfil_chrome(),
                headless=True,
                args=["--disable-blink-features=AutomationControlled"],
            )
        self._page = self._ctx.pages[0] if self._ctx.pages else self._ctx.new_page()
        self._page.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            if self._ctx:
                self._ctx.close()
        except Exception:
            pass
        try:
            if self._pw:
                self._pw.stop()
        except Exception:
            pass

    def _aguardar_ml(self, timeout_s=14.0):
        page = self._page
        fim = time.time() + timeout_s
        while time.time() < fim:
            url = page.url or ""
            if "account-verification" in url or "suspicious_traffic" in url:
                time.sleep(0.8)
                continue
            try:
                estado = page.evaluate("""() => {
                    if (document.querySelector('.ui-pdp-price, #price')) return 'pdp';
                    if (location.pathname.includes('/social/') &&
                        document.querySelector('a[href*="card-featured"], a[href*="recommendations_home_affiliate-profile"]')) {
                        return 'social';
                    }
                    const txt = document.body ? document.body.innerText : '';
                    if (/Publica[çc][ãa]o pausada|An[úu]ncio pausado|Produto esgotado/i.test(txt)) {
                        return 'pausado';
                    }
                    return 'aguardando';
                }""")
                if estado in ("pdp", "social", "pausado"):
                    return estado
            except Exception:
                # Página ainda navegando (desafio JS redirecionando)
                pass
            time.sleep(0.5)
        return "timeout"

    def buscar_ml(self, url):
        if not self._page:
            return None
        page = self._page
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=25000)
        except Exception:
            pass

        estado = self._aguardar_ml(14.0)
        if estado == "social":
            try:
                href = page.evaluate("""() => {
                    const a = document.querySelector('a[href*="card-featured"], a[href*="recommendations_home_affiliate-profile"]');
                    return a ? a.href : null;
                }""")
            except Exception:
                href = None
            if not href:
                return None
            try:
                page.goto(href, wait_until="domcontentloaded", timeout=25000)
            except Exception:
                pass
            estado = self._aguardar_ml(14.0)

        if estado != "pdp":
            return None

        try:
            dados = page.evaluate("""() => {
                const box = document.querySelector('.ui-pdp-price, #price');
                if (!box) return null;
                const deEl = box.querySelector('s.andes-money-amount, .ui-pdp-price__original-value .andes-money-amount');
                const porEl = box.querySelector('.ui-pdp-price__second-line .andes-money-amount')
                           || box.querySelector('.andes-money-amount:not(s)');
                const subEl = box.querySelector('.ui-pdp-price__subtitles');
                const getAmt = (el) => {
                    if (!el) return '';
                    const f = el.querySelector('.andes-money-amount__fraction');
                    const c = el.querySelector('.andes-money-amount__cents');
                    if (!f) return '';
                    return 'R$ ' + f.textContent.trim() + ',' + (c ? c.textContent.trim() : '00');
                };
                return {
                    de: getAmt(deEl),
                    por: getAmt(porEl),
                    sub: subEl ? subEl.innerText.replace(/\\s+/g, ' ').trim() : ''
                };
            }""")
        except Exception:
            return None

        if not dados:
            return None

        por_val = parse_brl(dados.get("por"))
        if not por_val:
            return None
        de_val = parse_brl(dados.get("de"))
        cartao = re.sub(r"\s*,\s*", ",", (dados.get("sub") or "").strip())
        # Remove ruídos comuns do subtítulo do ML se houver quebra
        cartao = re.sub(r"\s+", " ", cartao).strip()

        return {
            "preco_por": formatar_brl(por_val),
            "preco_de": formatar_brl(de_val) if (de_val and de_val > por_val) else "",
            "preco_cartao": cartao,
        }

    def buscar_web(self, url):
        if not self._page:
            return None
        page = self._page
        url_real = desempacotar_url(url)
        try:
            page.goto(url_real, wait_until="domcontentloaded", timeout=20000)
            page.wait_for_timeout(3000)
            titulo = (page.title() or "").lower()
            if "404" in titulo or "não encontrada" in titulo or "não é possível acessar" in titulo:
                return None
            dados = page.evaluate("""() => {
                const scripts = Array.from(document.querySelectorAll('script[type="application/ld+json"]'));
                for (const s of scripts) {
                    try {
                        const j = JSON.parse(s.textContent);
                        const arr = Array.isArray(j) ? j : [j];
                        for (const item of arr) {
                            const offers = item.offers ? (Array.isArray(item.offers) ? item.offers[0] : item.offers) : null;
                            if (offers && (offers.price || offers.lowPrice)) {
                                return {por: String(offers.price || offers.lowPrice)};
                            }
                        }
                    } catch(e) {}
                }
                const meta = document.querySelector('meta[itemprop="price"], meta[property="product:price:amount"]');
                if (meta && meta.content) return {por: meta.content};
                return null;
            }""")
        except Exception:
            return None

        if not dados:
            return None
        por_val = parse_brl(dados.get("por"))
        if not por_val:
            return None
        return {
            "preco_por": formatar_brl(por_val),
            "preco_de": "",
            "preco_cartao": "",
        }


def atualizar_catalogo_precos(catalog, log_fn=print):
    """Consulta os preços ao vivo de todos os produtos e atualiza `catalog` in-place."""
    stats = {"atualizados": 0, "alterados": 0, "mantidos": 0, "pulados": 0}

    with ColetorPlaywright() as browser:
        for prod in catalog:
            slug = prod.get("slug", "?")
            link = html_lib.unescape(prod.get("link") or "").strip()
            tipo = classificar_url(link)

            if tipo == "skip":
                stats["pulados"] += 1
                continue

            novo = None
            if tipo == "amazon":
                novo = buscar_preco_amazon(link)
            elif tipo == "ml":
                novo = browser.buscar_ml(link)
            else:
                novo = browser.buscar_web(link)

            if not novo or not parse_brl(novo.get("preco_por")):
                stats["mantidos"] += 1
                log_fn(f"  [Mantido] {slug}: não foi possível obter preço ao vivo ({tipo}).")
                continue

            stats["atualizados"] += 1
            antigo_por = prod.get("preco_por", "")
            v_antigo = parse_brl(antigo_por)
            v_novo = parse_brl(novo["preco_por"])

            mudou = (v_antigo is None) or (abs(v_novo - v_antigo) >= 0.01)
            prod["preco_por"] = novo["preco_por"]
            if novo.get("preco_de"):
                prod["preco_de"] = novo["preco_de"]
            elif mudou:
                prod["preco_de"] = ""

            if novo.get("preco_cartao"):
                prod["preco_cartao"] = novo["preco_cartao"]
            elif mudou and tipo == "ml":
                prod["preco_cartao"] = ""

            if mudou:
                if prod.get("cupom"):
                    prod["cupom"] = ""
                stats["alterados"] += 1
                log_fn(f"  [Alterado] {slug}: {antigo_por or '—'} -> {novo['preco_por']}")
            else:
                log_fn(f"  [Confirmado] {slug}: {novo['preco_por']}")

    return stats
