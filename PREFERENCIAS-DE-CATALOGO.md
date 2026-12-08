# Preferências de catálogo — Penner Tech

Regras de decisão do Renato sobre quais produtos/marcas podem aparecer na loja. **Toda IA ou
script que adicionar/alterar produto deve consultar este arquivo antes.**

O equivalente máquina-legível é `dados/preferencias-produtos.json` (o site não consome esse
arquivo; ele existe para humanos, scripts e agentes).

## Regras vigentes

### Robô aspirador — somente Xiaomi e Redroad (temporário)

- **Marcas permitidas:** Xiaomi e Redroad.
- **Bloqueada:** Electrolux (e qualquer outra marca, até o Renato dar OK).
- **Status:** restrição temporária — o Renato está analisando modelos melhores de outras marcas.
- **Motivo:** preferência dele em **08/12/2026**.
- **Produto ocultado:** `robo-aspirador-electrolux-erb61-wifi` (Robô Aspirador 4 em 1 Electrolux
  Wi-Fi Experience ERB61) — retirado das listagens, do catálogo e do sitemap; página guardada em
  `dados/produtos_ocultos/` (não foi apagada).
- **Revisar quando:** ele analisar modelos melhores de outras marcas e autorizar.
- **Como voltar atrás:** ver `dados/produtos_ocultos/robo-aspirador-electrolux-erb61-wifi.json`
  (passo a passo de restauração) e depois `python scripts/protege_produtos.py --rotina`.

## Como aplicar a regra (para IA/script)

1. Antes de adicionar produto, verifique a categoria/marca em `dados/preferencias-produtos.json`.
2. Se a marca não estiver em `marcas_permitidas`, **não adicione** — pergunte ao Renato.
3. Para **ocultar** um produto (sem apagar):
   - remover o `<article class="card">` de `index.html`, páginas de categoria e `promocoes.html`;
   - remover o objeto de `dados/produtos.json`;
   - remover o `<url>` de `sitemap.xml`;
   - mover `p/<slug>.html` para `dados/produtos_ocultos/` e registrar um JSON de metadados;
   - remover a entrada de `dados/produtos_protegidos.json` e os arquivos do slug em
     `dados/produtos_backup/`;
   - rodar `python scripts/protege_produtos.py --rotina`;
   - commit com `PROTECAO_PERMITIR_EXCLUSAO=1 git commit ...` (o hook de proteção exige a trava
     liberada para exclusões conscientes).
4. Nunca apagar imagem (`img/<slug>.jpg`) — preserva a restauração.
5. Ao restaurar, rode `--rotina` e atualize `dados/preferencias-produtos.json`.

## Histórico

| Data | Decisão |
|---|---|
| 08/12/2026 | Robô aspirador: somente Xiaomi e Redroad; Electrolux ERB61 ocultado do site |
