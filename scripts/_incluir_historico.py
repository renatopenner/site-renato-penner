import os, re, glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
nav_loja = re.compile(r'<a class="link[^"]*" href="(\.\./)?auto\.html">Auto</a>')

def process(caminho, prefixo):
    with open(caminho, "r", encoding="utf-8") as f:
        html = f.read()
    orig = html

    # 1) link no menu
    if f'{prefixo}historico.html' not in html:
        alvo = f'<a class="link " href="{prefixo}sobre.html">Sobre</a>'
        novo = f'<a class="link " href="{prefixo}historico.html">Histórico</a>' + alvo
        if alvo in html:
            html = html.replace(alvo, novo, 1)

    # 2) script
    if f'{prefixo}js/historico.js' not in html:
        tag = f'<script defer src="{prefixo}js/historico.js"></script>'
        if "</head>" in html:
            html = html.replace("</head>", tag + "</head>", 1)

    if html != orig:
        with open(caminho, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        return True
    return False

mudados = []
for caminho in glob.glob(os.path.join(ROOT, "*.html")):
    nome = os.path.basename(caminho)
    if nome == "historico.html":
        continue
    with open(caminho, "r", encoding="utf-8") as f:
        if not nav_loja.search(f.read()):
            continue
    if process(caminho, ""):
        mudados.append(nome)

print("raiz alterados:", len(mudados), mudados)

pdir = os.path.join(ROOT, "p")
pm = []
for caminho in glob.glob(os.path.join(pdir, "*.html")):
    with open(caminho, "r", encoding="utf-8") as f:
        if not nav_loja.search(f.read()):
            continue
    if process(caminho, "../"):
        pm.append(os.path.basename(caminho))
print("produtos alterados:", len(pm))
