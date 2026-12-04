(function () {
  const DATA_URL = 'dados/comparador.json';

  const LINHAS_NOTEBOOK = [
    { key: 'preco', label: 'Preço', numKey: 'preco_num', melhor: 'min' },
    { key: 'processador', label: 'Processador (CPU)' },
    { key: 'gpu', label: 'Placa de Vídeo (GPU)' },
    { key: 'ram', label: 'Memória RAM', numKey: 'ram_gb', melhor: 'max' },
    { key: 'armazenamento', label: 'Armazenamento', numKey: 'armazenamento_gb', melhor: 'max' },
    { key: 'tela', label: 'Tela', numKey: 'tela_nits', melhor: 'max' },
    { key: 'so', label: 'Sistema Operacional' },
    { key: 'conectividade', label: 'Conectividade' },
    { key: 'bateria', label: 'Bateria e Fonte', numKey: 'bateria_wh', melhor: 'max' },
    { key: 'peso', label: 'Peso', numKey: 'peso_kg', melhor: 'min' }
  ];

  const LINHAS_CELULAR = [
    { key: 'preco', label: 'Preço Médio', numKey: 'preco_num', melhor: 'min' },
    { key: 'processador', label: 'Processador (SoC)' },
    { key: 'ram', label: 'Memória RAM', numKey: 'ram_gb', melhor: 'max' },
    { key: 'armazenamento', label: 'Armazenamento', numKey: 'armazenamento_gb', melhor: 'max' },
    { key: 'tela', label: 'Tela', numKey: 'tela_nits', melhor: 'max' },
    { key: 'camera', label: 'Câmeras' },
    { key: 'bateria', label: 'Bateria e Carregamento', numKey: 'bateria_mah', melhor: 'max' },
    { key: 'conectividade', label: 'Conectividade' },
    { key: 'protecao', label: 'Proteção e Vidro' },
    { key: 'so', label: 'Sistema' },
    { key: 'peso', label: 'Peso', numKey: 'peso_g', melhor: 'min' }
  ];

  let dados = { notebooks: [], celulares: [] };
  let tipoAtual = 'notebooks';
  let selecionados = ['', '', ''];

  const elTabs = document.querySelectorAll('[data-tipo]');
  const elSelects = [
    document.getElementById('sel-1'),
    document.getElementById('sel-2'),
    document.getElementById('sel-3')
  ];
  const elDiff = document.getElementById('so-diferencas');
  const elTabela = document.getElementById('cmp-tabela');
  const elShare = document.getElementById('btn-compartilhar');
  const elShareMsg = document.getElementById('share-msg');

  function esc(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function listaAtual() {
    return dados[tipoAtual] || [];
  }

  function linhasAtuais() {
    return tipoAtual === 'notebooks' ? LINHAS_NOTEBOOK : LINHAS_CELULAR;
  }

  function preencherSelects() {
    const lista = listaAtual();
    elSelects.forEach((sel, idx) => {
      if (!sel) return;
      const opcional = idx === 2;
      let html = opcional ? '<option value="">— Nenhum (comparar 2) —</option>' : '';
      lista.forEach(item => {
        html += `<option value="${esc(item.slug)}">${esc(item.nome)} (${esc(item.perfil)})</option>`;
      });
      sel.innerHTML = html;
      if (selecionados[idx] && lista.some(x => x.slug === selecionados[idx])) {
        sel.value = selecionados[idx];
      } else if (!opcional && lista[idx]) {
        sel.value = lista[idx].slug;
        selecionados[idx] = lista[idx].slug;
      } else {
        sel.value = '';
        selecionados[idx] = '';
      }
    });
  }

  function indicesMelhores(modelos, linha) {
    if (!linha.numKey || !linha.melhor) return new Set();
    const vals = modelos.map(m => (typeof m[linha.numKey] === 'number' ? m[linha.numKey] : null));
    const validos = vals.filter(v => v !== null);
    if (validos.length < 2) return new Set();
    const alvo = linha.melhor === 'max' ? Math.max(...validos) : Math.min(...validos);
    const todosIguais = validos.every(v => v === alvo);
    if (todosIguais) return new Set();
    const winners = new Set();
    vals.forEach((v, i) => {
      if (v === alvo) winners.add(i);
    });
    return winners;
  }

  function render() {
    const lista = listaAtual();
    const modelos = selecionados
      .map(slug => lista.find(x => x.slug === slug))
      .filter(Boolean);

    if (modelos.length === 0) {
      elTabela.innerHTML = '<p style="padding:20px;color:var(--texto-sub)">Selecione ao menos um modelo para comparar.</p>';
      return;
    }

    const apenasDif = !!(elDiff && elDiff.checked);
    const linhas = linhasAtuais();

    let html = '<table class="cmp-table"><thead><tr><th class="cmp-col-spec">Especificação</th>';
    modelos.forEach(m => {
      const thumb = m.imagem
        ? `<img src="${esc(m.imagem)}" alt="${esc(m.nome)}" loading="lazy">`
        : `<div class="cmp-ico">${esc(m.icone || '💻')}</div>`;
      const btnCompra = m.link
        ? `<a class="btn" href="${esc(m.link)}" target="_blank" rel="sponsored nofollow noopener">Ver na ${esc(m.loja || 'Loja')} →</a>`
        : '';
      const btnDetalhes = m.pagina
        ? `<a class="btn ghost" href="${esc(m.pagina)}">Ficha completa</a>`
        : '';

      html += `<th class="cmp-col-item">
        <div class="cmp-head-card">
          <div class="cmp-thumb">${thumb}</div>
          <span class="cmp-perfil">${esc(m.perfil)}</span>
          <h3>${esc(m.nome)}</h3>
          <div class="cmp-preco">${esc(m.preco)}</div>
          <div class="cmp-actions">${btnCompra}${btnDetalhes}</div>
        </div>
      </th>`;
    });
    html += '</tr></thead><tbody>';

    let linhasExibidas = 0;
    linhas.forEach(linha => {
      const valores = modelos.map(m => m[linha.key] || '—');
      if (apenasDif && modelos.length > 1) {
        const iguais = valores.every(v => v === valores[0]);
        if (iguais) return;
      }
      linhasExibidas++;
      const melhores = indicesMelhores(modelos, linha);

      html += `<tr><td class="cmp-spec-label">${esc(linha.label)}</td>`;
      valores.forEach((val, idx) => {
        const win = melhores.has(idx);
        html += `<td class="${win ? 'cmp-best' : ''}">${esc(val)}${win ? ' <span class="cmp-badge">✓ Melhor</span>' : ''}</td>`;
      });
      html += '</tr>';
    });

    if (linhasExibidas === 0) {
      html += `<tr><td colspan="${modelos.length + 1}" style="text-align:center;color:var(--texto-sub);padding:22px">Os modelos selecionados têm exatamente as mesmas especificações nas linhas comparadas.</td></tr>`;
    }

    html += '</tbody></table>';
    elTabela.innerHTML = html;
  }

  function atualizarUrl() {
    const slugs = selecionados.filter(Boolean).join(',');
    const url = new URL(window.location.href);
    url.searchParams.set('tipo', tipoAtual);
    if (slugs) url.searchParams.set('m', slugs);
    window.history.replaceState({}, '', url.toString());
  }

  function aplicarParametrosUrl() {
    const params = new URLSearchParams(window.location.search);
    const t = params.get('tipo');
    if (t === 'notebooks' || t === 'celulares') {
      tipoAtual = t;
    }
    const m = params.get('m');
    if (m) {
      const arr = m.split(',').slice(0, 3);
      selecionados = [arr[0] || '', arr[1] || '', arr[2] || ''];
    }
    elTabs.forEach(btn => {
      btn.classList.toggle('on', btn.dataset.tipo === tipoAtual);
    });
  }

  elTabs.forEach(btn => {
    btn.addEventListener('click', () => {
      tipoAtual = btn.dataset.tipo;
      selecionados = ['', '', ''];
      elTabs.forEach(b => b.classList.toggle('on', b === btn));
      preencherSelects();
      render();
      atualizarUrl();
    });
  });

  elSelects.forEach((sel, idx) => {
    if (!sel) return;
    sel.addEventListener('change', () => {
      selecionados[idx] = sel.value;
      render();
      atualizarUrl();
    });
  });

  if (elDiff) {
    elDiff.addEventListener('change', render);
  }

  if (elShare) {
    elShare.addEventListener('click', async () => {
      atualizarUrl();
      try {
        await navigator.clipboard.writeText(window.location.href);
        if (elShareMsg) {
          elShareMsg.textContent = 'Link copiado!';
          setTimeout(() => { elShareMsg.textContent = ''; }, 2500);
        }
      } catch (e) {
        if (elShareMsg) elShareMsg.textContent = window.location.href;
      }
    });
  }

  fetch(DATA_URL)
    .then(r => r.json())
    .then(json => {
      dados = json;
      aplicarParametrosUrl();
      preencherSelects();
      render();
    })
    .catch(() => {
      elTabela.innerHTML = '<p style="padding:20px;color:var(--texto-sub)">Não foi possível carregar os modelos para comparação.</p>';
    });
})();
