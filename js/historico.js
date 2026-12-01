/* ============================================================
   Histórico de preços — Penner Tech
   Carrega dados/historico.json, injeta um botão "Histórico" em
   cada card/produto e abre um gráfico em modal.
   Nenhuma marcação das páginas precisa ser alterada.
   ============================================================ */
(function () {
  "use strict";

  var BASE = location.pathname.indexOf("/p/") !== -1 ? "../" : "";
  var CACHE = null;
  var PROMESSA = null;
  var MODAL = null;

  var fmt = function (v) {
    if (v == null || isNaN(v)) return "—";
    return v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
  };
  var fmtCurto = function (v) {
    if (v == null) return "—";
    return "R$ " + v.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  };
  var dataBR = function (iso) {
    if (!iso) return "—";
    var p = iso.split("-");
    return p[2] + "/" + p[1] + "/" + p[0];
  };
  var dataCurta = function (iso) {
    var p = iso.split("-");
    return p[2] + "/" + p[1];
  };
  var diasEntre = function (a, b) {
    return Math.round((new Date(b + "T12:00:00") - new Date(a + "T12:00:00")) / 86400000);
  };

  function carregar() {
    if (CACHE) return Promise.resolve(CACHE);
    if (PROMESSA) return PROMESSA;
    PROMESSA = fetch(BASE + "dados/historico.json", { cache: "no-cache" })
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then(function (j) {
        CACHE = j;
        return j;
      })
      .catch(function (e) {
        PROMESSA = null;
        throw e;
      });
    return PROMESSA;
  }

  function normalizaLink(u) {
    return (u || "").replace(/&amp;/g, "&").split("&matt_")[0].replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "").toLowerCase();
  }

  function slugDoCard(card, dados) {
    var a = card.querySelector('a[href*="/p/"]');
    if (a) {
      var m = /\/p\/([^\/?#]+)\.html/.exec(a.getAttribute("href") || "");
      if (m) return m[1];
    }
    if (!dados || !dados._links) {
      var mapa = {};
      if (dados) Object.keys(dados.produtos).forEach(function (s) {
        var l = normalizaLink(dados.produtos[s].link);
        if (l) mapa[l] = s;
      });
      if (dados) dados._links = mapa;
    }
    var href = card.querySelector("a[href^='http']");
    if (!href) return null;
    var chave = normalizaLink(href.getAttribute("href"));
    if (dados && dados._links && dados._links[chave]) return dados._links[chave];
    return null;
  }

  function slugDaPagina() {
    var m = /\/p\/([^\/?#]+)\.html/.exec(location.pathname);
    return m ? m[1] : null;
  }

  /* --------------------------------------------------- estilos */
  var CSS = `
  .hp-btn{display:inline-flex;align-items:center;gap:6px;font:inherit;font-size:13px;line-height:1;
    padding:9px 13px;border-radius:10px;border:1px solid var(--ghost-borda);background:var(--ghost-fundo);
    color:var(--texto-forte);cursor:pointer;transition:border-color .15s,color .15s,transform .15s;white-space:nowrap}
  .hp-btn:hover{border-color:var(--acento);color:var(--acento2);transform:translateY(-1px)}
  .hp-btn svg{flex:none}
  .hp-mini{display:inline-flex;align-items:center;gap:5px;margin-top:9px;font-size:12.5px;
    color:var(--texto-sub);background:none;border:none;padding:0;cursor:pointer;font-family:inherit}
  .hp-mini:hover{color:var(--acento2);text-decoration:underline}
  .hp-mini .hp-spark{display:inline-block;vertical-align:middle}
  .hp-mini--pagina{display:flex;margin-top:10px;font-size:12.8px}
  .hp-overlay{position:fixed;inset:0;z-index:9000;background:rgba(6,14,24,.55);backdrop-filter:blur(3px);
    display:flex;align-items:center;justify-content:center;padding:20px;animation:hp-fade .16s ease-out}
  @keyframes hp-fade{from{opacity:0}to{opacity:1}}
  .hp-panel{background:var(--card);color:var(--texto);border:1px solid var(--card-borda);border-radius:18px;
    box-shadow:0 24px 70px rgba(2,10,20,.35);width:min(720px,100%);max-height:91vh;overflow:auto;
    padding:22px 22px 18px;animation:hp-up .2s ease-out}
  @keyframes hp-up{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
  .hp-top{display:flex;align-items:flex-start;gap:12px;margin-bottom:6px}
  .hp-top h3{margin:0;font-size:17px;line-height:1.3;color:var(--texto);font-weight:650;flex:1}
  .hp-x{border:none;background:var(--bg2);color:var(--texto-sub);width:32px;height:32px;border-radius:9px;
    cursor:pointer;font-size:17px;line-height:1;flex:none}
  .hp-x:hover{background:var(--linha);color:var(--texto)}
  .hp-sub{font-size:12.8px;color:var(--texto-sub);margin:0 0 14px}
  .hp-sub a{color:var(--acento2)}
  .hp-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin:0 0 14px}
  .hp-stat{background:var(--bg2);border:1px solid var(--card-borda);border-radius:11px;padding:8px 10px}
  .hp-stat b{display:block;font-size:14.5px;color:var(--texto);font-weight:650;letter-spacing:-.2px}
  .hp-stat span{display:block;font-size:11px;color:var(--texto-sub);margin-top:2px;text-transform:uppercase;letter-spacing:.4px}
  .hp-stat.min b{color:var(--verde)}
  .hp-aba{display:flex;gap:6px;margin-bottom:8px}
  .hp-aba button{font:inherit;font-size:12px;padding:5px 11px;border-radius:999px;cursor:pointer;
    border:1px solid var(--chip-borda);background:var(--chip-fundo);color:var(--texto-sub)}
  .hp-aba button.on{background:var(--chip-on-fundo);border-color:var(--chip-on-borda);color:var(--chip-on-texto);font-weight:600}
  .hp-graf{position:relative;width:100%}
  .hp-graf svg{display:block;width:100%;height:auto;overflow:visible}
  .hp-tip{position:absolute;pointer-events:none;background:var(--card);border:1px solid var(--card-borda);
    border-radius:9px;padding:6px 9px;font-size:12px;color:var(--texto);box-shadow:var(--sombra);
    transform:translate(-50%,-130%);white-space:nowrap;opacity:0;transition:opacity .1s}
  .hp-tip b{color:var(--acento2)}
  .hp-nota{font-size:12.2px;color:var(--texto-sub);margin:12px 0 0;line-height:1.5}
  .hp-vazio{font-size:13px;color:var(--texto-sub);padding:10px 0}
  .hp-link-todos{display:inline-block;margin-top:12px;font-size:13px;color:var(--acento2);font-weight:600}
  @media(max-width:620px){.hp-stats{grid-template-columns:repeat(2,1fr)}.hp-panel{padding:18px 15px 15px;border-radius:14px}}
  `;

  if (!document.getElementById("hp-css")) {
    var st = document.createElement("style");
    st.id = "hp-css";
    st.textContent = CSS;
    document.head.appendChild(st);
  }

  /* --------------------------------------------------- gráfico */
  function svgSparkline(pontos, larg, alt) {
    var vals = pontos.map(function (p) { return p[1] != null ? p[1] : p[2]; }).filter(function (v) { return v != null; });
    if (vals.length < 2) return "";
    var min = Math.min.apply(null, vals), max = Math.max.apply(null, vals);
    if (max - min < 0.01) return ""; // preço estável: linha reta só polui o card
    var faixa = max - min || Math.max(max * 0.02, 1);
    var W = larg, H = alt;
    var x = function (i) { return (i / (vals.length - 1)) * (W - 2) + 1; };
    var y = function (v) { return H - 1 - ((v - min) / faixa) * (H - 2); };
    var d = vals.map(function (v, i) { return (i ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1); }).join(" ");
    var cor = vals[vals.length - 1] > vals[0] ? "#dc5b5b" : "var(--verde)";
    return '<svg class="hp-spark" width="' + W + '" height="' + H + '" viewBox="0 0 ' + W + " " + H + '" aria-hidden="true">' +
      '<path d="' + d + '" fill="none" stroke="' + cor + '" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/></svg>';
  }

  function desenharGrafico(pontos, opcoes) {
    opcoes = opcoes || {};
    var W = 640, H = 230, ml = 56, mr = 12, mt = 14, mb = 28;
    if (!pontos.length) return '<div class="hp-vazio">Ainda não há leituras de preço para este produto.</div>';
    var vals = pontos.map(function (p) { return p[1] != null ? p[1] : p[2]; });
    var validos = vals.filter(function (v) { return v != null; });
    if (!validos.length) return '<div class="hp-vazio">Ainda não há leituras de preço para este produto.</div>';
    var min = Math.min.apply(null, validos), max = Math.max.apply(null, validos);
    var faixa = max - min;
    var plano = faixa < 0.01;
    if (!faixa) { min = min * 0.97; max = max * 1.03 || 1; faixa = max - min; }
    var folga = faixa * 0.12;
    var yMin = Math.max(0, min - folga), yMax = max + folga;
    var iw = W - ml - mr, ih = H - mt - mb;
    var X = function (i) { return ml + (pontos.length === 1 ? iw / 2 : (i / (pontos.length - 1)) * iw); };
    var Y = function (v) { return mt + ih - ((v - yMin) / (yMax - yMin)) * ih; };

    var linhasY = "", passos = 4;
    var casas = (yMax - yMin) < 5 ? 2 : (yMax - yMin) < 50 ? 1 : 0;
    for (var g = 0; g <= passos; g++) {
      var val = yMin + ((yMax - yMin) * g) / passos;
      var yp = Y(val);
      linhasY += '<line x1="' + ml + '" y1="' + yp.toFixed(1) + '" x2="' + (W - mr) + '" y2="' + yp.toFixed(1) +
        '" stroke="var(--linha)" stroke-width="1" stroke-dasharray="' + (g === 0 ? "0" : "3 4") + '"/>';
      linhasY += '<text x="' + (ml - 8) + '" y="' + (yp + 3.5).toFixed(1) + '" text-anchor="end" font-size="10.5" fill="var(--texto-sub)">' +
        val.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas }) + "</text>";
    }

    var coords = pontos.map(function (p, i) {
      var v = p[1] != null ? p[1] : p[2];
      return v == null ? null : { i: i, x: X(i), y: Y(v), v: v, data: p[0] };
    }).filter(Boolean);

    var path = coords.map(function (c, i) { return (i ? "L" : "M") + c.x.toFixed(1) + " " + c.y.toFixed(1); }).join(" ");
    var area = path + " L" + coords[coords.length - 1].x.toFixed(1) + " " + (mt + ih) + " L" + coords[0].x.toFixed(1) + " " + (mt + ih) + " Z";

    var idxMax = 0, idxMin = 0;
    coords.forEach(function (c, i) { if (c.v > coords[idxMax].v) idxMax = i; if (c.v < coords[idxMin].v) idxMin = i; });

    var rotulosX = "";
    var marcas = pontos.length > 8 ? [0, Math.floor((pontos.length - 1) / 2), pontos.length - 1] : pontos.map(function (_, i) { return i; });
    marcas.forEach(function (i) {
      rotulosX += '<text x="' + X(i).toFixed(1) + '" y="' + (H - 8) + '" text-anchor="middle" font-size="10.5" fill="var(--texto-sub)">' +
        dataCurta(pontos[i][0]) + "</text>";
    });

    var marcas2 = "";
    if (!plano) [["min", idxMin, "var(--verde)"], ["max", idxMax, "#dc5b5b"]].forEach(function (t) {
      var c = coords[t[1]];
      if (!c) return;
      marcas2 += '<circle cx="' + c.x.toFixed(1) + '" cy="' + c.y.toFixed(1) + '" r="4.5" fill="' + t[2] + '" stroke="var(--card)" stroke-width="2"/>';
    });

    var pontosSvg = coords.map(function (c) {
      return '<circle class="hp-pt" cx="' + c.x.toFixed(1) + '" cy="' + c.y.toFixed(1) + '" r="9" fill="transparent" data-i="' + c.i +
        '" data-x="' + c.x.toFixed(1) + '" data-y="' + c.y.toFixed(1) + '" data-d="' + c.data + '" data-v="' + c.v + '"/>';
    }).join("");

    return '<svg viewBox="0 0 ' + W + " " + H + '" role="img" aria-label="Gráfico do histórico de preços">' +
      '<defs><linearGradient id="hp-grad" x1="0" y1="0" x2="0" y2="1">' +
      '<stop offset="0%" stop-color="var(--acento)" stop-opacity=".22"/>' +
      '<stop offset="100%" stop-color="var(--acento)" stop-opacity="0"/></linearGradient></defs>' +
      linhasY +
      '<path d="' + area + '" fill="url(#hp-grad)"/>' +
      '<path d="' + path + '" fill="none" stroke="var(--acento)" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>' +
      marcas2 + rotulosX + pontosSvg + "</svg>";
  }

  /* --------------------------------------------------- modal */
  function abrir(slug, periodo) {
    carregar().then(function (dados) {
      var p = dados.produtos[slug];
      if (!p) { window.location.href = BASE + "historico.html"; return; }
      fechar();
      periodo = periodo || 0;
      MODAL = document.createElement("div");
      MODAL.className = "hp-overlay";
      MODAL.innerHTML = '<div class="hp-panel" role="dialog" aria-modal="true" aria-label="Histórico de preços"></div>';
      document.body.appendChild(MODAL);
      document.body.style.overflow = "hidden";

      function render() {
        var pontos = p.pontos.slice();
        if (periodo) {
          var corte = new Date(); corte.setDate(corte.getDate() - periodo);
          var iso = corte.toISOString().slice(0, 10);
          var f = pontos.filter(function (pt) { return pt[0] >= iso; });
          if (f.length >= 2) pontos = f;
        }
        var precos = pontos.map(function (pt) { return pt[1] != null ? pt[1] : pt[2]; }).filter(function (v) { return v != null; });
        var vMin = precos.length ? Math.min.apply(null, precos) : null;
        var vMax = precos.length ? Math.max.apply(null, precos) : null;
        var primeiro = precos.length ? precos[0] : null;
        var varPct = primeiro ? ((p.atual - primeiro) / primeiro) * 100 : 0;
        var corVar = varPct > 0.05 ? "#dc5b5b" : varPct < -0.05 ? "var(--verde)" : "var(--texto-sub)";
        var diasUltimo = p.data ? diasEntre(p.data, new Date().toISOString().slice(0, 10)) : 0;

        var abas = [
          [30, "30 dias"], [90, "90 dias"], [0, "Tudo"]
        ].map(function (a) {
          return '<button type="button" data-p="' + a[0] + '" class="' + (periodo === a[0] ? "on" : "") + '">' + a[1] + "</button>";
        }).join("");

        MODAL.querySelector(".hp-panel").innerHTML =
          '<div class="hp-top"><h3>' + (p.t || slug) + "</h3>" +
          '<button class="hp-x" type="button" aria-label="Fechar">✕</button></div>' +
          '<p class="hp-sub">' + (p.loja ? p.loja + " · " : "") + (p.n || pontos.length) + " leitura" + ((p.n || pontos.length) > 1 ? "s" : "") +
          " desde " + dataBR(p.pontos[0] ? p.pontos[0][0] : p.data) +
          " · preço atual registrado em " + dataBR(p.data) + (diasUltimo > 1 ? " (há " + diasUltimo + " dias)" : "") + "</p>" +
          '<div class="hp-stats">' +
          '<div class="hp-stat"><b>' + fmtCurto(p.atual) + "</b><span>preço atual</span></div>" +
          '<div class="hp-stat min"><b>' + fmtCurto(vMin) + "</b><span>mínimo</span></div>" +
          '<div class="hp-stat"><b>' + fmtCurto(vMax) + "</b><span>máximo</span></div>" +
          '<div class="hp-stat"><b style="color:' + corVar + '">' + (varPct > 0 ? "+" : "") + varPct.toFixed(1).replace(".", ",") + "%</b><span>variação</span></div>" +
          "</div>" +
          '<div class="hp-aba">' + abas + "</div>" +
          '<div class="hp-graf">' + desenharGrafico(pontos) + '<div class="hp-tip"></div></div>' +
          '<p class="hp-nota">Cada ponto é a leitura do preço publicado na loja naquele dia. ' +
          "O histórico começa na primeira conferência registrada" + (dados.primeira_leitura ? " (" + dataBR(dados.primeira_leitura) + ")" : "") + ". " +
          "Preço de vitrine; confirme sempre na loja antes de comprar.</p>" +
          '<a class="hp-link-todos" href="' + BASE + 'historico.html">Ver histórico de todos os produtos →</a>';

        var panel = MODAL.querySelector(".hp-panel");
        panel.querySelector(".hp-x").onclick = fechar;
        panel.querySelectorAll(".hp-aba button").forEach(function (b) {
          b.onclick = function () { periodo = parseInt(b.getAttribute("data-p"), 10); render(); };
        });

        var grafico = panel.querySelector(".hp-graf");
        var tip = grafico.querySelector(".hp-tip");
        grafico.querySelectorAll(".hp-pt").forEach(function (c) {
          c.addEventListener("mouseenter", function () {
            var r = grafico.getBoundingClientRect();
            var x = (parseFloat(c.getAttribute("data-x")) / 640) * r.width;
            var y = (parseFloat(c.getAttribute("data-y")) / 230) * (r.height * 1);
            tip.innerHTML = "<b>" + fmtCurto(parseFloat(c.getAttribute("data-v"))) + "</b><br>" + dataBR(c.getAttribute("data-d"));
            tip.style.left = x + "px";
            tip.style.top = y + "px";
            tip.style.opacity = "1";
          });
          c.addEventListener("mouseleave", function () { tip.style.opacity = "0"; });
        });
      }

      render();
      MODAL.addEventListener("click", function (e) { if (e.target === MODAL) fechar(); });
      document.addEventListener("keydown", esc);
      var x = MODAL.querySelector(".hp-x");
      if (x) x.focus();
    }).catch(function (e) {
      console.warn("[historico] falha ao carregar:", e);
    });
  }

  function esc(e) { if (e.key === "Escape") fechar(); }

  function fechar() {
    if (!MODAL) return;
    MODAL.remove();
    MODAL = null;
    document.body.style.overflow = "";
    document.removeEventListener("keydown", esc);
  }

  /* --------------------------------------------------- injeção */
  var ICONE = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l6-6 4 4 7-7"/><path d="M17 8h4v4"/></svg>';

  function injetar() {
    carregar().then(function (dados) {
      var pag = slugDaPagina();
      if (pag && dados.produtos[pag]) {
        var preco = document.querySelector(".preco");
        var btns = document.querySelector(".btns");
        if (preco && !document.querySelector(".hp-mini--pagina")) {
          var lp = document.createElement("button");
          lp.type = "button";
          lp.className = "hp-mini hp-mini--pagina";
          var pdat = dados.produtos[pag];
          lp.innerHTML = ICONE + "<span>Ver histórico de preços" + (pdat.n > 1 ? " · " + pdat.n + " leituras desde " + dataBR(pdat.pontos[0][0]) : "") + "</span>";
          lp.onclick = function () { abrir(pag); };
          preco.parentNode.insertBefore(lp, preco.nextSibling);
        } else if (btns && !btns.querySelector(".hp-btn")) {
          var b = document.createElement("button");
          b.type = "button";
          b.className = "hp-btn";
          b.innerHTML = ICONE + "<span>Histórico de preços</span>";
          b.onclick = function () { abrir(pag); };
          btns.appendChild(b);
        }
      }

      document.querySelectorAll(".card").forEach(function (card) {
        if (card.querySelector(".hp-mini")) return;
        var slug = slugDoCard(card, dados);
        if (!slug || !dados.produtos[slug]) return;
        var p = dados.produtos[slug];
        var ancora = card.querySelector(".preco") || card;
        var el = document.createElement("button");
        el.type = "button";
        el.className = "hp-mini";
        var spark = svgSparkline(p.pontos.slice(-30), 46, 14);
        var icoMini = '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 16l5-5 3.5 3.5L21 5"/><path d="M16 5h5v5"/></svg>';
        el.innerHTML = (spark || icoMini) + "<span>histórico de preços</span>";
        el.onclick = function (e) { e.preventDefault(); e.stopPropagation(); abrir(slug); };
        ancora.parentNode.insertBefore(el, ancora.nextSibling);
      });
    }).catch(function () { /* sem histórico publicado: nada acontece */ });
  }

  window.historicoPrecos = { abrir: abrir, dados: carregar };

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", injetar);
  else injetar();
})();
