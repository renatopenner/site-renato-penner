"""Baixa a foto real de um produto e normaliza para o cartão da loja (1120x840, fundo branco).

Uso:
  python ferramentas/foto_produto.py <slug-ou-nome-arquivo> <url-da-imagem> [...]

Baixa cada URL (na ordem), aceita a primeira que abrir como imagem >= 500px,
recorta as bordas brancas/transparentes, centraliza num canvas 1120x840 com
margem de 5% e grava img/<nome>.jpg + img/<nome>.webp.
"""
import io
import os
import sys
import urllib.request

from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
W, H = 1120, 840


def baixar(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        "Accept-Language": "pt-BR,pt;q=0.9",
        "Referer": "https://" + url.split("/")[2] + "/",
    })
    with urllib.request.urlopen(req, timeout=45) as r:
        return Image.open(io.BytesIO(r.read()))


def recortar(im):
    im = im.convert("RGBA")
    # remove fundo uniforme (branco ou transparente) das bordas
    alfa = im.split()[-1]
    fundo = Image.new("RGBA", im.size, (255, 255, 255, 255))
    fundo.alpha_composite(im)
    rgb = fundo.convert("RGB")
    from PIL import ImageChops
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, (255, 255, 255)))
    caixa = diff.getbbox()
    if caixa:
        w, h = caixa[2] - caixa[0], caixa[3] - caixa[1]
        if w > im.size[0] * 0.35 and h > im.size[1] * 0.35:
            margem = int(max(w, h) * 0.02)
            caixa = (max(0, caixa[0] - margem), max(0, caixa[1] - margem),
                     min(im.size[0], caixa[2] + margem), min(im.size[1], caixa[3] + margem))
            rgb = rgb.crop(caixa)
    return rgb


def compor(rgb):
    margem = 0.055
    limite = (int(W * (1 - 2 * margem)), int(H * (1 - 2 * margem)))
    r = min(limite[0] / rgb.size[0], limite[1] / rgb.size[1])
    novo = (max(1, int(rgb.size[0] * r)), max(1, int(rgb.size[1] * r)))
    rgb = rgb.resize(novo, Image.LANCZOS)
    tela = Image.new("RGB", (W, H), (255, 255, 255))
    tela.paste(rgb, ((W - novo[0]) // 2, (H - novo[1]) // 2))
    return tela


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 1
    nome = sys.argv[1]
    if nome.endswith((".jpg", ".webp")):
        nome = nome.rsplit(".", 1)[0]
    for url in sys.argv[2:]:
        try:
            im = baixar(url)
        except Exception as e:
            print("  falhou", url[:80], "->", str(e)[:60])
            continue
        if min(im.size) < 500:
            print("  pequena demais", im.size, url[:80])
            continue
        tela = compor(recortar(im))
        jpg = os.path.join(REPO, "img", nome + ".jpg")
        webp = os.path.join(REPO, "img", nome + ".webp")
        tela.save(jpg, "JPEG", quality=90, optimize=True, progressive=True)
        tela.save(webp, "WEBP", quality=86, method=5)
        print("ok", nome, "<-", im.size, "|", round(os.path.getsize(jpg) / 1024), "KB jpg")
        return 0
    print("nenhuma imagem usável para", nome)
    return 2


if __name__ == "__main__":
    sys.exit(main())
