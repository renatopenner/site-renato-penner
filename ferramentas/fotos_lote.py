"""Busca foto de produto (fundo claro) no Bing Imagens, baixa a melhor e grava o card 1120x840.

Uso: python ferramentas/fotos_lote.py spec.json
spec.json = {"nome-do-arquivo-sem-extensao": "termo de busca", ...}

Para cada item: procura, testa até 14 candidatas, aceita a de fundo mais claro
(brilho das bordas >= 200) com pelo menos 600px, grava img/<nome>.jpg e .webp.
Relatório em JSON no stdout.
"""
import asyncio
import io
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request

import websockets
from PIL import Image, ImageStat

CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1120, 840
PORT = 9547


async def buscar(spec):
    prof = os.path.join(os.environ.get("TEMP", "."), "binglote")
    p = subprocess.Popen([CHROME, "--headless=new", f"--remote-debugging-port={PORT}",
                          f"--user-data-dir={prof}", "--no-first-run", "--no-default-browser-check",
                          f"--user-agent={UA}", "--lang=pt-BR", "--window-size=1400,1000", "about:blank"])
    res = {}
    try:
        v = None
        for _ in range(60):
            try:
                v = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=2))
                if v:
                    break
            except Exception:
                time.sleep(0.5)
        ws_url = [t for t in v if t["type"] == "page"][0]["webSocketDebuggerUrl"]
        async with websockets.connect(ws_url, max_size=80 * 1024 * 1024) as ws:
            n = [0]

            async def cmd(m, **pr):
                n[0] += 1
                await ws.send(json.dumps({"id": n[0], "method": m, "params": pr}))
                while True:
                    x = json.loads(await ws.recv())
                    if x.get("id") == n[0]:
                        return x.get("result", {})

            await cmd("Page.enable")
            await cmd("Emulation.setUserAgentOverride", userAgent=UA, acceptLanguage="pt-BR,pt;q=0.9")
            for nome, q in spec.items():
                url = ("https://www.bing.com/images/search?q=" + urllib.parse.quote(q)
                       + "&qft=+filterui:imagesize-large&form=IRFLTR")
                await cmd("Page.navigate", url=url)
                await asyncio.sleep(6)
                r = await cmd("Runtime.evaluate", returnByValue=True, expression="""(function(){
                  var o=[];document.querySelectorAll('a.iusc').forEach(function(a){
                    try{var m=JSON.parse(a.getAttribute('m'));o.push(m.murl)}catch(e){}});
                  return JSON.stringify(o.slice(0,24))})()""")
                res[nome] = json.loads((r.get("result") or {}).get("value") or "[]")
    finally:
        p.terminate()
    return res


def claridade(im):
    w, h = im.size
    k = max(4, int(min(w, h) * 0.06))
    partes = [im.crop((0, 0, w, k)), im.crop((0, h - k, w, h)),
              im.crop((0, 0, k, h)), im.crop((w - k, 0, w, h))]
    return sum(ImageStat.Stat(b).mean[0] for b in partes) / 4


def compor(rgb):
    m = 0.055
    lim = (int(W * (1 - 2 * m)), int(H * (1 - 2 * m)))
    r = min(lim[0] / rgb.size[0], lim[1] / rgb.size[1])
    nv = (max(1, int(rgb.size[0] * r)), max(1, int(rgb.size[1] * r)))
    rgb = rgb.resize(nv, Image.LANCZOS)
    tela = Image.new("RGB", (W, H), (255, 255, 255))
    tela.paste(rgb, ((W - nv[0]) // 2, (H - nv[1]) // 2))
    return tela


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    urls = asyncio.run(buscar(spec))
    rel = {}
    for nome, lista in urls.items():
        escolhida = None
        for u in lista[:14]:
            try:
                req = urllib.request.Request(u, headers={"User-Agent": UA,
                                                         "Referer": "https://" + u.split("/")[2] + "/"})
                im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=25).read())).convert("RGB")
            except Exception:
                continue
            if min(im.size) < 600:
                continue
            b = claridade(im)
            if b < 200:
                continue
            if escolhida is None or im.size[0] * im.size[1] > escolhida[2]:
                escolhida = (im, u, im.size[0] * im.size[1], b)
        if not escolhida:
            rel[nome] = {"ok": False}
            print(nome, "-> nada claro o suficiente")
            continue
        im, u, _, b = escolhida
        tela = compor(im)
        tela.save(os.path.join(REPO, "img", nome + ".jpg"), "JPEG", quality=90, optimize=True, progressive=True)
        tela.save(os.path.join(REPO, "img", nome + ".webp"), "WEBP", quality=86, method=5)
        rel[nome] = {"ok": True, "de": im.size, "brilho": round(b), "url": u}
        print(nome, "->", im.size, "brilho", round(b), u[:80])
    print(json.dumps(rel, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
