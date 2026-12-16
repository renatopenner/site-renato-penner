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

P = {
    "slug": "roteador-xiaomi-wifi-7",
    "titulo_card": "Roteador Xiaomi Wi-Fi 7 (MLO Dual/Tri-Band · Alta Velocidade)",
    "h1": "Roteador Xiaomi Wi-Fi 7 — Alta Velocidade, Baixa Latência (MLO) e Portas Gigabit",
    "meta_desc": "Roteador Xiaomi Wi-Fi 7 com tecnologia Multi-Link Operation (MLO), OFDMA, canais amplos de alta taxa de transferência e cobertura estável para fibra óptica, streaming e homelab.",
    "cat": "AliExpress",
    "cat_css": "perifericos",
    "categoria_nome": "Periféricos",
    "sub": "Wi-Fi 7 (802.11be) · Multi-Link Operation (MLO) · OFDMA · Baixa latência para fibra e jogos",
    "resumo": "Roteador Xiaomi com padrão Wi-Fi 7 (802.11be) projetado para extrair o máximo de planos de fibra óptica de alta velocidade, reduzindo picos de latência com MLO e suportando dezenas de dispositivos conectados simultaneamente.",
    "link": "https://s.click.aliexpress.com/e/_c37isv9B",
    "img_origem_hi": "https://ae-pic-a1.aliexpress-media.com/kf/S2b6f47421e584926a65e2a1313fe1e010.jpg",
    "img_origem": "https://ae-pic-a1.aliexpress-media.com/kf/S2b6f47421e584926a65e2a1313fe1e010.jpg_350x350.jpg",
    "porque": "Para quem já tem internet fibra de 500 Mbps a 1 Gbps e sofre com engasgos quando vários celulares, TVs e computadores usam a rede ao mesmo tempo, o padrão Wi-Fi 7 traz um salto real de eficiência espectral e estabilidade via MLO (Multi-Link Operation). É uma opção com ótimo custo-benefício para atualizar a rede sem pagar preços proibitivos de linhas corporativas.",
    "destaques": [
        ("Padrão Wi-Fi 7 (802.11be)", "Nova geração sem fio com maior eficiência de espectro, modulação 4K-QAM e menor latência em ambientes congestionados"),
        ("Multi-Link Operation (MLO)", "Permite que dispositivos compatíveis combinem bandas simultaneamente para manter conexão estável e ping baixo"),
        ("Ideal para fibra e múltiplos aparelhos", "OFDMA e MU-MIMO otimizam o tráfego simultâneo de smartphones, notebooks, TVs 4K e dispositivos de casa inteligente"),
        ("Design térmico otimizado", "Construção pensada para dissipação contínua de calor em operação 24/7 sem perda de desempenho"),
    ],
    "ficha": [
        "Marca: Xiaomi · Linha: Roteador Wi-Fi 7",
        "Padrão sem fio: IEEE 802.11be (Wi-Fi 7), retrocompatível com Wi-Fi 6 / 5 / 4",
        "Recursos principais: MLO (Multi-Link Operation), 4K-QAM, OFDMA, MU-MIMO, WPA3",
        "Aplicação: fibra óptica de alta velocidade, streaming 4K, acesso remoto, home office e IoT",
        "Link oficial da oferta: AliExpress (conferir versão/tomada e estoque no anúncio)",
    ],
    "pros": [
        "Suporte ao padrão Wi-Fi 7 (802.11be) com excelente custo-benefício frente a concorrentes nacionais",
        "Redução perceptível de variação de latência em jogos, videochamadas e acesso remoto",
        "Retrocompatível com todos os celulares, notebooks e dispositivos Wi-Fi 5 e Wi-Fi 6 atuais",
    ],
    "contras": [
        "Compra internacional via AliExpress — conferir no anúncio o padrão de plugue da fonte e impostos/Remessa Conforme no checkout",
        "Para aproveitar MLO e taxas máximas, o celular ou placa de rede do notebook também precisa suportar Wi-Fi 7",
    ],
    "para_quem": "Quem quer atualizar o roteador da operadora para um modelo Wi-Fi 7 moderno, com melhor estabilidade para fibra óptica, streaming 4K, trabalho remoto e casa conectada.",
}

def download_image():
    raw = None
    for url in (P["img_origem_hi"], P["img_origem"]):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
            if len(raw) > 5000:
                print("Downloaded image from:", url, "bytes:", len(raw))
                break
        except Exception as e:
            print("Fallback from", url, e)
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im.thumbnail((MARCA_W - 40, MARCA_H - 40), Image.Resampling.LANCZOS)
    tela = Image.new("RGB", (MARCA_W, MARCA_H), "white")
    tela.paste(im, ((MARCA_W - im.width) // 2, (MARCA_H - im.height) // 2))
    dest = os.path.join(BASE, "img", f"{P['slug']}.png")
    tela.save(dest, optimize=True)
    print("Saved image:", dest, tela.size)

def bloco_preco():
    return f'<div class="preco"><span class="por">Ver preço na oferta</span><small>conferido em {DATA} · AliExpress</small></div>'

def card():
    busca = re.sub(r"[^a-z0-9 ]", " ", P["titulo_card"].lower())
    busca = re.sub(r"\s+", " ", busca).strip()
    return f'''<article class="card" data-cat="{P['cat_css']}" data-busca="{busca} {P['slug'].replace('-', ' ')} xiaomi wifi 7 roteador">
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
    ini = template.index('<main class="wrap">')
    fim = template.index('</main>') + len('</main>')
    cabeca = template[:ini]
    cauda = template[fim:]

    cabeca = re.sub(r"<title>.*?</title>", f"<title>{P['titulo_card']} — Penner Tech</title>", cabeca, flags=re.S)
    cabeca = re.sub(r'<meta name="description" content="[^"]*"', f'<meta name="description" content="{P["meta_desc"]}"', cabeca)
    cabeca = re.sub(r'<link rel="canonical" href="[^"]*"', f'<link rel="canonical" href="https://loja.pennertech.com.br/p/{P["slug"]}.html"', cabeca)
    cabeca = re.sub(r'<meta property="og:title" content="[^"]*"', f'<meta property="og:title" content="{P["titulo_card"]} — Penner Tech"', cabeca)
    cabeca = re.sub(r'<meta property="og:description" content="[^"]*"', f'<meta property="og:description" content="{P["meta_desc"]}"', cabeca)
    cabeca = re.sub(r'<meta property="og:url" content="[^"]*"', f'<meta property="og:url" content="https://loja.pennertech.com.br/p/{P["slug"]}.html"', cabeca)
    cabeca = re.sub(r'<meta name="build" content="[^"]*"', '<meta name="build" content="2026-12-15 23:45">', cabeca)
    cabeca = cabeca.replace('class="link on"', 'class="link "')
    cabeca = cabeca.replace(f'class="link " href="../{P["cat_css"]}.html"', f'class="link on" href="../{P["cat_css"]}.html"')

    destaques = "".join(f'<li class="dt"><strong>{t}:</strong> {d}</li>' for t, d in P["destaques"])
    ficha = "".join(f'<li class="dt">{x}</li>' for x in P["ficha"])
    pros = "".join(f'<li class="ok">{x}</li>' for x in P["pros"])
    contras = "".join(f'<li class="no">{x}</li>' for x in P["contras"])

    corpo = f'''<main class="wrap">
  <div class="migalha"><a href="../index.html">Início</a> /
    <a href="../{P['cat_css']}.html">{P['categoria_nome']}</a> / {P['titulo_card']}</div>
  <section class="prod">
    <div class="foto"><a href="{P['link']}" target="_blank" rel="sponsored nofollow noopener" title="Ver oferta no AliExpress"><img src="../img/{P['slug']}.png" alt="{P['titulo_card']}"></a></div>
    <div>
      <span class="cat" style="color:#38bdf8;font-size:11px;font-weight:800;letter-spacing:.1em">{P['cat']}</span>
      <h1>{P['h1']}</h1>
      <div class="pmeta">{P['sub']}</div>
      {bloco_preco()}
      <div class="btns" style="margin-top:18px">
        <a class="btn" href="{P['link']}" target="_blank" rel="sponsored nofollow noopener">Ver oferta no AliExpress →</a>
      </div>
      <div class="box"><h4>Por que eu recomendo</h4><p style="color:#c6d5e2;font-size:14.5px">{P['porque']}</p></div>
      <div class="box"><h4>Destaques e Funções</h4><ul>{destaques}</ul></div>
      <div class="box"><h4>Ficha Técnica e Conteúdo</h4><ul>{ficha}</ul></div>
      <div class="box"><h4>Prós</h4><ul>{pros}</ul><h4 style="margin-top:14px">Contras</h4><ul>{contras}</ul></div>
      <div class="box"><h4>Para quem serve</h4><p style="color:#c6d5e2;font-size:14.5px">{P['para_quem']}</p></div>
    </div>
  </section>
</main>'''

    ld = (f'<script type="application/ld+json">{{"@context": "https://schema.org", "@type": "Product", '
          f'"name": "{P["titulo_card"]}", "description": "{P["meta_desc"]}", '
          f'"image": "https://loja.pennertech.com.br/img/{P["slug"]}.png", '
          f'"offers": {{"@type": "Offer", "url": "{P["link"]}", "availability": "https://schema.org/InStock"}}}}</script>')
    cauda = re.sub(r'<script type="application/ld\+json">.*?</script>', ld, cauda, count=1, flags=re.S)
    return cabeca + corpo + cauda

def main():
    download_image()
    template = open(os.path.join(BASE, "p", "hub-7-em-1-usb-c-3a.html"), encoding="utf-8").read()
    with open(os.path.join(BASE, "p", f"{P['slug']}.html"), "w", encoding="utf-8") as f:
        f.write(build_page(template))
    print("Created p/roteador-xiaomi-wifi-7.html")

    cj = os.path.join(BASE, "dados", "produtos.json")
    dados = json.load(open(cj, encoding="utf-8"))
    if not any(x.get("slug") == P["slug"] for x in dados):
        dados.append({
            "slug": P["slug"],
            "title": P["titulo_card"],
            "file": f"{P['slug']}.html",
            "cat": P["cat"],
            "link": P["link"],
            "preco_de": "",
            "preco_por": "",
            "preco_cartao": "",
            "cupom": "",
            "ultima_conferencia": DATA,
        })
        json.dump(dados, open(cj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print("Updated dados/produtos.json")

    for page in ("index.html", "perifericos.html"):
        cp = os.path.join(BASE, page)
        h = open(cp, encoding="utf-8").read()
        if P["slug"] not in h:
            pos = h.find('<article class="card"')
            pos = h.rfind("\n", 0, pos) + 1
            h = h[:pos] + card() + "\n    " + h[pos:]
            open(cp, "w", encoding="utf-8").write(h)
            print("Inserted card into", page)

    sm = os.path.join(BASE, "sitemap.xml")
    s = open(sm, encoding="utf-8").read()
    if f"{P['slug']}.html" not in s:
        item = f"  <url><loc>https://loja.pennertech.com.br/p/{P['slug']}.html</loc><lastmod>2026-12-15</lastmod></url>\n"
        s = s.replace("</urlset>", item + "</urlset>")
        open(sm, "w", encoding="utf-8").write(s)
        print("Updated sitemap.xml")

if __name__ == "__main__":
    main()
