import io
import json
import os
import re
import urllib.request
from PIL import Image, ImageFilter, ImageDraw

BASE = r"C:\Temp\site-renato-penner"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/156.0 Safari/537.36"}
DATA = "15/12/2026"
MARCA_W, MARCA_H = 1120, 840

P = {
    "slug": "roteador-xiaomi-be5000-wifi-7",
    "titulo_card": "Roteador Xiaomi BE5000 Wi-Fi 7 (Porta 2.5G + Mesh)",
    "h1": "Roteador Xiaomi BE5000 Wi-Fi 7 — 5000 Mbps, Rede Mesh, 1× Porta 2.5G e 3× Gigabit",
    "meta_desc": "Roteador Xiaomi BE5000 Wi-Fi 7 (802.11be) com taxa combinada de até 5000 Mbps, suporte a Mesh, 1 porta Ethernet 2.5G e 3 portas Gigabit para fibra óptica e homelab.",
    "cat": "AliExpress",
    "cat_css": "perifericos",
    "categoria_nome": "Periféricos",
    "sub": "Wi-Fi 7 (802.11be) · Até 5000 Mbps · 1× Porta 2.5G + 3× Gigabit · Suporte Mesh",
    "resumo": "Versão avançada da linha Wi-Fi 7 da Xiaomi: entrega até 5000 Mbps sem fio combinados, suporte a rede Mesh e porta Ethernet 2.5 Gbps para planos de fibra acima de 1 Gbps, NAS ou servidor local.",
    "link": "https://s.click.aliexpress.com/e/_c3x6yBDB",
    "img_url": "https://ae-pic-a1.aliexpress-media.com/kf/S48e80ef6bb8244988253ccb67c45c8c21.jpg",
    "porque": "Se o seu plano de fibra já passa de 1 Gbps ou você usa NAS / servidor local (homelab) em casa, a porta Ethernet de 2.5 Gbps faz toda a diferença frente a roteadores comuns limitados a 1 Gbps. Somado ao padrão Wi-Fi 7 (5000M) e suporte a Mesh, o Xiaomi BE5000 entrega folga real para múltiplos dispositivos.",
    "destaques": [
        ("Wi-Fi 7 até 5000 Mbps", "Maior largura de banda e eficiência MLO para conexões simultâneas em alta velocidade"),
        ("1× Porta Ethernet 2.5G + 3× Gigabit", "Permite entrada de fibra acima de 1 Gbps ou ligação rápida em NAS/PC principal sem gargalo"),
        ("Wi-Fi 7 Mesh Networking", "Compatível com expansão em malha (Mesh) com outros roteadores Xiaomi compatíveis"),
        ("5 Antenas de Alto Ganho", "Maior estabilidade de cobertura em apartamentos médios e escritórios"),
    ],
    "ficha": [
        "Marca: Xiaomi · Modelo: Router BE5000",
        "Padrão sem fio: IEEE 802.11be (Wi-Fi 7), até 5000 Mbps combinados",
        "Portas Ethernet: 1× 2.5G + 3× 1000 Mbps (Gigabit)",
        "Recursos: Wi-Fi 7 Mesh, MLO, OFDMA, WPA3",
        "Oferta: AliExpress (conferir plugue da fonte e versão no anúncio)",
    ],
    "pros": [
        "Porta 2.5 Gbps dedicada + 3 portas Gigabit no mesmo roteador",
        "Taxa combinada de até 5000 Mbps e suporte nativo a rede Mesh",
        "Excelente opção para fibra de 1 Gbps+ e uso com servidor/NAS local",
    ],
    "contras": [
        "Compra internacional via AliExpress — conferir plugue da fonte e tributos no checkout",
        "Para aproveitar 2.5G cabeado no PC/NAS, a placa de rede ou switch também precisa ser 2.5G",
    ],
    "para_quem": "Quem quer um roteador Wi-Fi 7 mais forte que os modelos de entrada, com porta 2.5G e suporte a Mesh para fibra de alta velocidade e homelab.",
}

def make_image():
    b = urllib.request.urlopen(urllib.request.Request(P["img_url"], headers=UA), timeout=30).read()
    im = Image.open(io.BytesIO(b)).convert("RGB")
    # Crop 14px from edges to remove orange border
    im = im.crop((14, 14, im.width - 14, im.height - 14))
    bg = im.resize((1120, 1120), Image.Resampling.LANCZOS).crop((0, 140, 1120, 980)).filter(ImageFilter.GaussianBlur(28))
    fg = im.resize((840, 840), Image.Resampling.LANCZOS)
    mask = Image.new("L", (840, 840), 255)
    d = ImageDraw.Draw(mask)
    for i in range(36):
        a = int(255 * (i / 36))
        d.line([(i, 0), (i, 839)], fill=a)
        d.line([(839 - i, 0), (839 - i, 839)], fill=a)
    bg.paste(fg, (140, 0), mask)
    dest_loja = os.path.join(BASE, "img", f"{P['slug']}.png")
    dest_news = r"C:\NoticiasPennerTech\img\roteador-xiaomi-be5000-wifi-7.png"
    bg.save(dest_loja, optimize=True)
    bg.save(dest_news, optimize=True)
    print("Saved BE5000 image to Loja & Noticias:", bg.size)

def bloco_preco():
    return f'<div class="preco"><span class="por">Ver preço na oferta</span><small>conferido em {DATA} · {P["cat"]}</small></div>'

def card():
    busca = re.sub(r"[^a-z0-9 ]", " ", P["titulo_card"].lower())
    busca = re.sub(r"\s+", " ", busca).strip()
    return f'''<article class="card" data-cat="{P['cat_css']}" data-busca="{busca} {P['slug'].replace('-', ' ')} roteador xiaomi be5000 wifi 7 2.5g mesh">
      <div class="thumbwrap"><a class="thumb" href="{P['link']}" target="_blank" rel="sponsored nofollow noopener"><span class="badge">{P['cat']}</span><img src="img/{P['slug']}.png" alt="{P['titulo_card']}" loading="lazy"></a></div>
      <div class="body">
        <span class="cat">{P['categoria_nome']}</span>
        <h3><a href="p/{P['slug']}.html" style="color:inherit">{P['titulo_card']}</a></h3>
        <span class="sub">{P['sub']}</span>
        <p class="resumo">{P['resumo']}</p>
        {bloco_preco()}
        <div class="btns">
          <a class="btn" href="{P['link']}" target="_blank" rel="sponsored nofollow noopener">Ver oferta →</a><a class="btn ghost" href="p/{P['slug']}.html">Detalhes</a>
        </div>
      </div>
    </article>'''

def build_page(template):
    ini = template.index('<div class="shell-main">')
    fim = template.index('</main>')
    cabeca = template[:ini]
    cauda = template[fim:]

    cabeca = re.sub(r"<title>.*?</title>", f"<title>{P['titulo_card']} — Penner Tech</title>", cabeca, flags=re.S)
    cabeca = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{P["meta_desc"]}"', cabeca)
    cabeca = re.sub(r'<link rel="canonical" href="[^"]*"', f'<link rel="canonical" href="https://loja.pennertech.com.br/p/{P["slug"]}.html"', cabeca)
    cabeca = re.sub(r'<meta property="og:title" content="[^"]*"', f'<meta property="og:title" content="{P["titulo_card"]} — Penner Tech"', cabeca)
    cabeca = re.sub(r'<meta property="og:description" content="[^"]*"', f'<meta property="og:description" content="{P["meta_desc"]}"', cabeca)
    cabeca = re.sub(r'<meta property="og:url" content="[^"]*"', f'<meta property="og:url" content="https://loja.pennertech.com.br/p/{P["slug"]}.html"', cabeca)

    destaques = "".join(f'<li class="dt"><strong>{t}:</strong> {d}</li>' for t, d in P["destaques"])
    ficha = "".join(f'<li class="dt">{x}</li>' for x in P["ficha"])
    pros = "".join(f'<li class="ok">{x}</li>' for x in P["pros"])
    contras = "".join(f'<li class="no">{x}</li>' for x in P["contras"])

    corpo = f'''<div class="shell-main">
  <div class="migalha"><a href="../index.html">Início</a> /
    <a href="../{P['cat_css']}.html">{P['categoria_nome']}</a> / {P['titulo_card']}</div>
  <section class="prod">
    <div class="foto"><a href="{P['link']}" target="_blank" rel="sponsored nofollow noopener" title="Ver oferta no {P['cat']}"><img width="1120" height="840" fetchpriority="high" src="../img/{P['slug']}.png" alt="{P['titulo_card']}"></a></div>
    <div>
      <span class="cat" style="color:var(--acento);font-size:11px;font-weight:800;letter-spacing:.1em">{P['cat']}</span>
      <h1>{P['h1']}</h1>
      <div class="pmeta">{P['sub']}</div>
      {bloco_preco()}
      <div class="btns" style="margin-top:18px">
        <a class="btn" href="{P['link']}" target="_blank" rel="sponsored nofollow noopener">Ver oferta no {P['cat']} →</a>
      </div>
      <div class="box"><h2>Por que eu recomendo</h2><p style="color:var(--texto-corpo);font-size:14.5px">{P['porque']}</p></div>
      <div class="box"><h2>Destaques e Funções</h2><ul>{destaques}</ul></div>
      <div class="box"><h2>Ficha Técnica e Conteúdo</h2><ul>{ficha}</ul></div>
      <div class="box"><h2>Prós</h2><ul>{pros}</ul><h2 style="margin-top:14px">Contras</h2><ul>{contras}</ul></div>
      <div class="box"><h2>Para quem serve</h2><p style="color:var(--texto-corpo);font-size:14.5px">{P['para_quem']}</p></div>
    </div>
  </section>
</div>
'''
    ld = '<script type="application/ld+json">' + json.dumps({
        "@context": "https://schema.org",
        "@type": "Product",
        "name": P["titulo_card"],
        "description": P["meta_desc"],
        "image": f"https://loja.pennertech.com.br/img/{P['slug']}.png",
        "offers": {"@type": "Offer", "url": P["link"], "availability": "https://schema.org/InStock"},
    }, ensure_ascii=False) + '</script>'
    cauda = re.sub(r'<script type="application/ld\+json">.*?</script>', ld, cauda, count=1, flags=re.S)
    return cabeca + corpo + cauda

def main():
    make_image()
    template = open(os.path.join(BASE, "p", "hub-7-em-1-usb-c-3a.html"), encoding="utf-8").read()
    with open(os.path.join(BASE, "p", f"{P['slug']}.html"), "w", encoding="utf-8") as fh:
        fh.write(build_page(template))

    cj = os.path.join(BASE, "dados", "produtos.json")
    dados = json.load(open(cj, encoding="utf-8"))
    if not any(x.get("slug") == P["slug"] for x in dados):
        dados.append({
            "slug": P["slug"], "title": P["titulo_card"], "file": f"{P['slug']}.html",
            "cat": P["cat"], "link": P["link"], "preco_de": "", "preco_por": "",
            "preco_cartao": "", "cupom": "", "ultima_conferencia": DATA,
        })
        json.dump(dados, open(cj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    for page in ("index.html", "perifericos.html"):
        cp = os.path.join(BASE, page)
        h = open(cp, encoding="utf-8").read()
        if P["slug"] not in h:
            pos = h.find('<article class="card"')
            pos = h.rfind("\n", 0, pos) + 1
            h = h[:pos] + card() + "\n    " + h[pos:]
            open(cp, "w", encoding="utf-8").write(h)

    sm = os.path.join(BASE, "sitemap.xml")
    s = open(sm, encoding="utf-8").read()
    if f"{P['slug']}.html" not in s:
        item = f"  <url><loc>https://loja.pennertech.com.br/p/{P['slug']}.html</loc><lastmod>2026-12-15</lastmod></url>\n"
        s = s.replace("</urlset>", item + "</urlset>")
        open(sm, "w", encoding="utf-8").write(s)
    print("BE5000 added to Loja!")

if __name__ == "__main__":
    main()
