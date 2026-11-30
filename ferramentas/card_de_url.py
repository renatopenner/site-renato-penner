"""Grava o card 1120x840 (fundo branco, margem 5,5%) a partir de uma URL escolhida.

Uso: python ferramentas/card_de_url.py <nome> <url>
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


def main():
    nome, url = sys.argv[1], sys.argv[2]
    if nome.endswith((".jpg", ".webp", ".png")):
        nome = nome.rsplit(".", 1)[0]
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               "Referer": "https://" + url.split("/")[2] + "/"})
    im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=45).read())).convert("RGB")
    m = 0.055
    lim = (int(W * (1 - 2 * m)), int(H * (1 - 2 * m)))
    r = min(lim[0] / im.size[0], lim[1] / im.size[1])
    nv = (max(1, int(im.size[0] * r)), max(1, int(im.size[1] * r)))
    im = im.resize(nv, Image.LANCZOS)
    tela = Image.new("RGB", (W, H), (255, 255, 255))
    tela.paste(im, ((W - nv[0]) // 2, (H - nv[1]) // 2))
    tela.save(os.path.join(REPO, "img", nome + ".jpg"), "JPEG", quality=90, optimize=True, progressive=True)
    tela.save(os.path.join(REPO, "img", nome + ".webp"), "WEBP", quality=86, method=5)
    print("ok", nome, "<-", im.size)


if __name__ == "__main__":
    main()
