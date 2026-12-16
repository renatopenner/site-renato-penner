import io
import json
import os
import re
import urllib.request
from PIL import Image

BASE = r"C:\Temp\site-renato-penner"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/156.0 Safari/537.36"}
DATA = "15/12/2026"
MARCA_W, MARCA_H = 1120, 840

PRODUTOS = [
    {
        "slug": "roteador-xiaomi-wifi-7",
        "titulo_card": "Roteador Xiaomi Wi-Fi 7 (MLO · Alta Velocidade)",
        "h1": "Roteador Xiaomi Wi-Fi 7 — Alta Velocidade, MLO e Baixa Latência",
        "meta_desc": "Roteador Xiaomi Wi-Fi 7 com tecnologia Multi-Link Operation (MLO), OFDMA e alta taxa de transferência para fibra óptica, streaming 4K e homelab.",
        "cat": "AliExpress",
        "cat_css": "perifericos",
        "categoria_nome": "Periféricos",
        "sub": "Wi-Fi 7 (802.11be) · Multi-Link Operation (MLO) · OFDMA · Baixa latência para fibra",
        "resumo": "Roteador Xiaomi com padrão Wi-Fi 7 (802.11be) projetado para extrair o máximo de planos de fibra óptica de alta velocidade, reduzindo picos de latência com MLO.",
        "link": "https://s.click.aliexpress.com/e/_c37isv9B",
        "preco_de": "",
        "preco_por": "",
        "preco_cartao": "",
        "desconto": "",
        "img_urls": [
            "https://ae-pic-a1.aliexpress-media.com/kf/S2b6f47421e584926a65e2a1313fe1e010.jpg",
            "https://ae-pic-a1.aliexpress-media.com/kf/S2b6f47421e584926a65e2a1313fe1e010.jpg_350x350.jpg",
        ],
        "porque": "Para quem já tem internet fibra de 500 Mbps a 1 Gbps e sofre com engasgos quando vários celulares, TVs e computadores usam a rede ao mesmo tempo, o padrão Wi-Fi 7 traz um salto real de eficiência espectral e estabilidade via MLO (Multi-Link Operation).",
        "destaques": [
            ("Padrão Wi-Fi 7 (802.11be)", "Modulação 4K-QAM e maior eficiência em ambientes congestionados"),
            ("Multi-Link Operation (MLO)", "Combina bandas simultaneamente para manter conexão estável e ping baixo"),
            ("OFDMA e MU-MIMO", "Otimiza tráfego simultâneo de smartphones, notebooks, TVs 4K e IoT"),
            ("Retrocompatível", "Funciona normalmente com todos os celulares e notebooks Wi-Fi 5 e Wi-Fi 6 atuais"),
        ],
        "ficha": [
            "Marca: Xiaomi · Linha: Roteador Wi-Fi 7",
            "Padrão sem fio: IEEE 802.11be (Wi-Fi 7)",
            "Recursos: MLO (Multi-Link Operation), 4K-QAM, OFDMA, MU-MIMO, WPA3",
            "Oferta: AliExpress (conferir versão de plugue e estoque no anúncio)",
        ],
        "pros": [
            "Suporte ao padrão Wi-Fi 7 (802.11be) com ótimo custo-benefício",
            "Redução de variação de latência em videochamadas, acesso remoto e jogos",
            "Retrocompatível com toda a linha Wi-Fi 5/6",
        ],
        "contras": [
            "Compra internacional via AliExpress — conferir plugue da fonte e tributos no checkout",
            "Velocidade máxima exige cliente (celular ou placa) compatível com Wi-Fi 7",
        ],
        "para_quem": "Quem quer atualizar o roteador da operadora para Wi-Fi 7 com bom custo-benefício via importação.",
    },
    {
        "slug": "roteador-huawei-wifi-be3-wifi-7",
        "titulo_card": "Roteador HUAWEI WiFi BE3 3.6 Gbps Dual-Band Wi-Fi 7",
        "h1": "Roteador HUAWEI WiFi BE3 3.6 Gbps Dual-Band Wi-Fi 7 com Diagnóstico Visual e Controle Parental",
        "meta_desc": "Roteador HUAWEI WiFi BE3 3.6 Gbps Dual-Band Wi-Fi 7 branco com visualização de diagnóstico Wi-Fi, controle parental e suporte MLO para fibra óptica.",
        "cat": "Mercado Livre",
        "cat_css": "perifericos",
        "categoria_nome": "Periféricos",
        "sub": "Wi-Fi 7 Dual-Band até 3.6 Gbps · Diagnóstico visual de sinal · Controle parental · Branco",
        "resumo": "Roteador HUAWEI WiFi BE3 com padrão Wi-Fi 7 de até 3,6 Gbps combinados, mapa visual de diagnóstico de cobertura e controle parental integrado — vendido no Brasil pelo Mercado Livre.",
        "link": "https://meli.la/2TSbK7p",
        "preco_de": "",
        "preco_por": "R$ 246,90",
        "preco_cartao": "",
        "desconto": "",
        "img_urls": [
            "https://http2.mlstatic.com/D_NQ_NP_838276-MLA81124674805_122024-P.webp",
        ],
        "porque": "O HUAWEI WiFi BE3 entrega Wi-Fi 7 oficial no Brasil por cerca de R$ 246,90 com entrega rápida via Mercado Livre. Além da velocidade de até 3,6 Gbps Dual-Band e MLO, traz o aplicativo Huawei AI Life com diagnóstico visual de interferência e controle parental prático.",
        "destaques": [
            ("Wi-Fi 7 Dual-Band até 3,6 Gbps", "Suporte a MLO e modulação 4K-QAM para maior estabilidade e menor latência"),
            ("Visualização de Diagnóstico Wi-Fi", "Mapa de sinal e detecção de pontos fracos direto pelo app oficial"),
            ("Controle Parental Integrado", "Limites de horário, bloqueio de sites e gestão de dispositivos da casa"),
            ("Entrega Nacional", "Disponível no Mercado Livre com envio rápido e garantia no Brasil"),
        ],
        "ficha": [
            "Marca: Huawei · Modelo: WiFi BE3 (Branco)",
            "Padrão: IEEE 802.11be (Wi-Fi 7) Dual-Band até 3,6 Gbps",
            "Recursos: Diagnóstico visual de Wi-Fi, Controle Parental, MLO, WPA3",
            "Cor: Branco",
        ],
        "pros": [
            "Wi-Fi 7 com preço muito competitivo (R$ 246,90 conferido) já no Brasil",
            "App completo com diagnóstico visual de rede e controle parental",
            "Instalação simples em minutos com retrocompatibilidade Wi-Fi 5/6",
        ],
        "contras": [
            "Modelo Dual-Band (2.4 GHz + 5 GHz): não possui rádio dedicado de 6 GHz",
        ],
        "para_quem": "Quem quer entrar no Wi-Fi 7 comprando no Brasil com entrega rápida, app intuitivo e ótimo custo-benefício.",
    },
]

def download_image(p):
    raw = None
    for url in p["img_urls"]:
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
            if len(raw) > 3000:
                break
        except Exception as e:
            print("Img err:", url, e)
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im.thumbnail((MARCA_W - 40, MARCA_H - 40), Image.Resampling.LANCZOS)
    tela = Image.new("RGB", (MARCA_W, MARCA_H), "white")
    tela.paste(im, ((MARCA_W - im.width) // 2, (MARCA_H - im.height) // 2))
    dest = os.path.join(BASE, "img", f"{p['slug']}.png")
    tela.save(dest, optimize=True)
    print("Saved img:", dest, tela.size)

def bloco_preco(p):
    if p["preco_por"]:
        return f'<div class="preco"><span class="por">por {p["preco_por"]}</span><small>preço conferido em {DATA} · {p["cat"]}</small></div>'
    return f'<div class="preco"><span class="por">Ver preço na oferta</span><small>conferido em {DATA} · {p["cat"]}</small></div>'

def card(p):
    busca = re.sub(r"[^a-z0-9 ]", " ", p["titulo_card"].lower())
    busca = re.sub(r"\s+", " ", busca).strip()
    return f'''<article class="card" data-cat="{p['cat_css']}" data-busca="{busca} {p['slug'].replace('-', ' ')} roteador wifi 7">
      <div class="thumbwrap"><a class="thumb" href="{p['link']}" target="_blank" rel="sponsored nofollow noopener"><span class="badge">{p['cat']}</span><img src="img/{p['slug']}.png" alt="{p['titulo_card']}" loading="lazy"></a></div>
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

def build_page(p, template):
    ini = template.index('<div class="shell-main">')
    fim = template.index('</main>')
    cabeca = template[:ini]
    cauda = template[fim:]

    cabeca = re.sub(r"<title>.*?</title>", f"<title>{p['titulo_card']} — Penner Tech</title>", cabeca, flags=re.S)
    cabeca = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{p["meta_desc"]}"', cabeca)
    cabeca = re.sub(r'<link rel="canonical" href="[^"]*"', f'<link rel="canonical" href="https://loja.pennertech.com.br/p/{p["slug"]}.html"', cabeca)
    cabeca = re.sub(r'<meta property="og:title" content="[^"]*"', f'<meta property="og:title" content="{p["titulo_card"]} — Penner Tech"', cabeca)
    cabeca = re.sub(r'<meta property="og:description" content="[^"]*"', f'<meta property="og:description" content="{p["meta_desc"]}"', cabeca)
    cabeca = re.sub(r'<meta property="og:url" content="[^"]*"', f'<meta property="og:url" content="https://loja.pennertech.com.br/p/{p["slug"]}.html"', cabeca)

    destaques = "".join(f'<li class="dt"><strong>{t}:</strong> {d}</li>' for t, d in p["destaques"])
    ficha = "".join(f'<li class="dt">{x}</li>' for x in p["ficha"])
    pros = "".join(f'<li class="ok">{x}</li>' for x in p["pros"])
    contras = "".join(f'<li class="no">{x}</li>' for x in p["contras"])

    corpo = f'''<div class="shell-main">
  <div class="migalha"><a href="../index.html">Início</a> /
    <a href="../{p['cat_css']}.html">{p['categoria_nome']}</a> / {p['titulo_card']}</div>
  <section class="prod">
    <div class="foto"><a href="{p['link']}" target="_blank" rel="sponsored nofollow noopener" title="Ver oferta no {p['cat']}"><img width="1120" height="840" fetchpriority="high" src="../img/{p['slug']}.png" alt="{p['titulo_card']}"></a></div>
    <div>
      <span class="cat" style="color:var(--acento);font-size:11px;font-weight:800;letter-spacing:.1em">{p['cat']}</span>
      <h1>{p['h1']}</h1>
      <div class="pmeta">{p['sub']}</div>
      {bloco_preco(p)}
      <div class="btns" style="margin-top:18px">
        <a class="btn" href="{p['link']}" target="_blank" rel="sponsored nofollow noopener">Ver oferta no {p['cat']} →</a>
      </div>
      <div class="box"><h2>Por que eu recomendo</h2><p style="color:var(--texto-corpo);font-size:14.5px">{p['porque']}</p></div>
      <div class="box"><h2>Destaques e Funções</h2><ul>{destaques}</ul></div>
      <div class="box"><h2>Ficha Técnica e Conteúdo</h2><ul>{ficha}</ul></div>
      <div class="box"><h2>Prós</h2><ul>{pros}</ul><h2 style="margin-top:14px">Contras</h2><ul>{contras}</ul></div>
      <div class="box"><h2>Para quem serve</h2><p style="color:var(--texto-corpo);font-size:14.5px">{p['para_quem']}</p></div>
    </div>
  </section>
</div>
'''
    preco_num = re.sub(r"[^\d,]", "", p["preco_por"]).replace(".", "").replace(",", ".") if p["preco_por"] else ""
    offer = {"@type": "Offer", "url": p["link"], "availability": "https://schema.org/InStock"}
    if preco_num:
        offer["price"] = preco_num
        offer["priceCurrency"] = "BRL"
    ld = '<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org",
        "@type": "Product",
        "name": p["titulo_card"],
        "description": p["meta_desc"],
        "image": f"https://loja.pennertech.com.br/img/{p['slug']}.png",
        "offers": offer,
    }, ensure_ascii=False) + '</script>'
    cauda = re.sub(r'<script type="application/ld\+json">.*?</script>', ld, cauda, count=1, flags=re.S)
    return cabeca + corpo + cauda

def main():
    template = open(os.path.join(BASE, "p", "hub-7-em-1-usb-c-3a.html"), encoding="utf-8").read()
    cj = os.path.join(BASE, "dados", "produtos.json")
    dados = json.load(open(cj, encoding="utf-8"))
    by_slug = {x["slug"]: x for x in dados}

    for p in PRODUTOS:
        download_image(p)
        with open(os.path.join(BASE, "p", f"{p['slug']}.html"), "w", encoding="utf-8") as fh:
            fh.write(build_page(p, template))
        print("Built page:", p["slug"])

        if p["slug"] not in by_slug:
            dados.append({
                "slug": p["slug"], "title": p["titulo_card"], "file": f"{p['slug']}.html",
                "cat": p["cat"], "link": p["link"], "preco_de": p["preco_de"],
                "preco_por": p["preco_por"], "preco_cartao": p["preco_cartao"],
                "cupom": "", "ultima_conferencia": DATA,
            })

        for page in ("index.html", "perifericos.html"):
            cp = os.path.join(BASE, page)
            h = open(cp, encoding="utf-8").read()
            if p["slug"] not in h:
                pos = h.find('<article class="card"')
                pos = h.rfind("\n", 0, pos) + 1
                h = h[:pos] + card(p) + "\n    " + h[pos:]
                open(cp, "w", encoding="utf-8").write(h)
                print("Inserted card into", page, "->", p["slug"])

        sm = os.path.join(BASE, "sitemap.xml")
        s = open(sm, encoding="utf-8").read()
        if f"{p['slug']}.html" not in s:
            item = f"  <url><loc>https://loja.pennertech.com.br/p/{p['slug']}.html</loc><lastmod>2026-12-15</lastmod></url>\n"
            s = s.replace("</urlset>", item + "</urlset>")
            open(sm, "w", encoding="utf-8").write(s)

    json.dump(dados, open(cj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("All done!")

if __name__ == "__main__":
    main()
