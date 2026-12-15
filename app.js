// Navegação por Abas
function switchTab(tabId) {
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab-btn').forEach(b => {
    b.classList.remove('active');
    b.setAttribute('aria-selected', 'false');
  });
  const panel = document.getElementById('tab-' + tabId);
  if (panel) panel.classList.add('active');
  const btn = document.querySelector(`.tab-btn[data-tab="${tabId}"]`);
  if (btn) {
    btn.classList.add('active');
    btn.setAttribute('aria-selected', 'true');
  }
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

// Controle de Capítulos do Vídeo Tutorial
function seekVideo(seconds) {
  const video = document.getElementById('tutorialVideo');
  if (video) {
    video.currentTime = seconds;
    video.play().catch(() => {});
  }
}

// Simulador Didático R$ 100
const simData = {
  pre: {
    note: '<strong>Até 2024 (Sem DRU):</strong> De cada R$ 100 pagos pelas hidrelétricas, R$ 80,36 iam para Estados e Municípios e R$ 19,64 para a União (sendo R$ 2,68 para a Fonte 1066 — Gestão das Águas).',
    segments: [
      { label: 'Municípios (58,04%)', pct: 58.04, color: '#0369a1' },
      { label: 'Estados/DF (22,32%)', pct: 22.32, color: '#0284c7' },
      { label: 'ANA (10,71%)', pct: 10.71, color: '#0d9488' },
      { label: 'FNDCT (3,57%)', pct: 3.57, color: '#6366f1' },
      { label: 'MME (2,68%)', pct: 2.68, color: '#8b5cf6' },
      { label: 'Fonte 1066 (2,68%)', pct: 2.68, color: '#d97706' }
    ]
  },
  pos: {
    note: '<strong>A partir de 2025 (Com DRU de 30% na União — EC nº 135/2024):</strong> Estados e Municípios continuam protegidos com R$ 80,36. Já a parcela da União sofre corte de 30% (R$ 5,89 vão para o Tesouro livre / DRU). A Fonte 1066 cai para R$ 1,88 a cada R$ 100 — e 99,18% disso ainda fica retido na Reserva 0Z00!',
    segments: [
      { label: 'Municípios (58,04%)', pct: 58.04, color: '#0369a1' },
      { label: 'Estados/DF (22,32%)', pct: 22.32, color: '#0284c7' },
      { label: 'ANA (7,50%)', pct: 7.50, color: '#0d9488' },
      { label: 'DRU Tesouro (5,89%)', pct: 5.89, color: '#dc2626' },
      { label: 'FNDCT (2,50%)', pct: 2.50, color: '#6366f1' },
      { label: 'MME (1,88%)', pct: 1.88, color: '#8b5cf6' },
      { label: 'Fonte 1066 (1,87%)', pct: 1.87, color: '#d97706' }
    ]
  }
};

function setSimMode(mode) {
  const data = simData[mode];
  const bar = document.getElementById('simBar');
  const legend = document.getElementById('simLegend');
  const note = document.getElementById('simNote');

  document.getElementById('btnSimPre').className = mode === 'pre' ? 'btn btn-primary' : 'btn btn-secondary';
  document.getElementById('btnSimPos').className = mode === 'pos' ? 'btn btn-primary' : 'btn btn-secondary';

  bar.innerHTML = data.segments.map(s =>
    `<div class="sim-seg" style="width:${s.pct}%; background:${s.color};" title="${s.label}: R$ ${s.pct.toFixed(2)}">${s.pct >= 7 ? 'R$ ' + s.pct.toFixed(1) : ''}</div>`
  ).join('');

  legend.innerHTML = data.segments.map(s =>
    `<div class="sim-item"><span class="sim-dot" style="background:${s.color}"></span><div><strong>${s.label}</strong><br/><span>R$ ${s.pct.toFixed(2).replace('.', ',')}</span></div></div>`
  ).join('');

  note.innerHTML = `<p>${data.note}</p>`;
}

function showDataStatus(message) {
  const banner = document.getElementById('dataStatusBanner');
  if (!banner) return;
  banner.innerHTML = `<p><strong>Aviso de carregamento:</strong> ${message}</p>`;
  banner.style.display = 'block';
}

// Inicialização dos Gráficos Chart.js e Status de Atualização Diária
document.addEventListener('DOMContentLoaded', async () => {
  setSimMode('pos');

  // Valores padrão (fallback caso aberto via file://)
  let cfurh10y = [1.513, 1.625, 1.801, 1.863, 1.633, 2.127, 2.237, 2.378, 2.601, 2.620];
  let vsPloa = [550.0, 1150.66, 1560.0, 3060.0, 2000.0, 2500.0, 2000.0, 432.15, 467.56, 300.0, 94.08];
  let vsEmp = [343.76, 370.30, 1153.59, 3005.96, 1530.0, 1113.88, 1771.0, 310.52, 467.56, 300.0, null];
  let mmeResumo = [
    { ano: 2023, ploa_total: 84316377, empenhado: 73165545, acao_00oe_ploa: 36918501, acao_2000_ploa: 42371499, acao_218t_ploa: 0, outras_ploa: 5026377 },
    { ano: 2024, ploa_total: 98065433, empenhado: 65224855, acao_00oe_ploa: 0, acao_2000_ploa: 61500000, acao_218t_ploa: 29065306, outras_ploa: 7500127 },
    { ano: 2025, ploa_total: 108856688, empenhado: 31479096, acao_00oe_ploa: 57618832, acao_2000_ploa: 34600001, acao_218t_ploa: 12500000, outras_ploa: 4137855 },
    { ano: 2026, ploa_total: 83948635, empenhado: 0, acao_00oe_ploa: 83948635, acao_2000_ploa: 0, acao_218t_ploa: 0, outras_ploa: 0 }
  ];
  let mmeDetalhado = [];

  try {
    const [resData, resStatus] = await Promise.all([
      fetch('data/dados_consolidados.json?v=' + Date.now()),
      fetch('data/ultima_atualizacao.json?v=' + Date.now())
    ]);
    if (!resData.ok) {
      throw new Error(`HTTP ${resData.status} ao carregar dados consolidados`);
    }
    const json = await resData.json();
    if (Array.isArray(json.serie_10_anos) && json.serie_10_anos.length === 10) {
      cfurh10y = json.serie_10_anos.map((d, i) => {
        if (i === 9 && d.cfurh_loa_brl) return +(d.cfurh_loa_brl / 1e9).toFixed(3);
        return d.cfurh_aneel_brl ? +(d.cfurh_aneel_brl / 1e9).toFixed(3) : cfurh10y[i];
      });
      vsPloa = [...json.serie_10_anos.map(d => +(d.acao_20vs_ploa / 1000).toFixed(2)), 94.08];
      vsEmp = [...json.serie_10_anos.map(d => +(d.acao_20vs_emp_134_1066 / 1000).toFixed(2)), null];
    }
    if (Array.isArray(json.fonte_1053_mme_uo_32101_resumo) && json.fonte_1053_mme_uo_32101_resumo.length > 0) {
      mmeResumo = json.fonte_1053_mme_uo_32101_resumo;
    }
    if (Array.isArray(json.fonte_1053_mme_uo_32101_detalhado)) {
      mmeDetalhado = json.fonte_1053_mme_uo_32101_detalhado;
    }
    if (resStatus.ok) {
      const st = await resStatus.json();
      const el = document.getElementById('syncStatus');
      if (el && st.ultima_verificacao) {
        el.textContent = `🔄 Rotina diária automática (SIOP & ANEEL) • Última verificação: ${st.ultima_verificacao}`;
      }
    }
  } catch (err) {
    const syncEl = document.getElementById('syncStatus');
    if (syncEl) {
      syncEl.textContent = '⚠️ Modo offline / contingência: exibindo série consolidada local.';
    }
    showDataStatus(`Não foi possível atualizar os datasets remotos (${err?.message || 'modo offline'}). Exibindo valores de contingência.`);
  }

  if (typeof Chart === 'undefined') {
    showDataStatus('A biblioteca de gráficos (Chart.js) não pôde ser carregada. As tabelas e indicadores continuam disponíveis.');
    return;
  }

  Chart.defaults.font.family = "'Inter', sans-serif";
  Chart.defaults.color = '#334155';

  // Gráfico 1: Arrecadação CFURH 10 anos (ANEEL oficial 2017-2025 + LOA 2026)
  new Chart(document.getElementById('chartCfurh10y'), {
    type: 'bar',
    data: {
      labels: ['2017', '2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025', '2026*'],
      datasets: [{
        label: 'Arrecadação CFURH Apurada ANEEL / LOA 2026 (R$ Bilhões)',
        data: cfurh10y,
        backgroundColor: (ctx) => {
          if (ctx.dataIndex === 4) return '#f59e0b'; // destaque 2021 crise hídrica
          return ctx.dataIndex >= 6 ? '#0369a1' : '#38bdf8';
        },
        borderRadius: 6
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (ctx) => {
              if (ctx.dataIndex === 4) return `R$ ${ctx.raw.toFixed(3)} bilhão (ANEEL oficial — crise hídrica)`;
              if (ctx.dataIndex === 9) return `R$ ${ctx.raw.toFixed(3)} bilhões (Estimativa LOA/MPO; apuração ANEEL em curso)`;
              return `R$ ${ctx.raw.toFixed(3)} bilhões (ANEEL oficial)`;
            }
          }
        }
      },
      scales: {
        y: { beginAtZero: true, title: { display: true, text: 'R$ Bilhões' } }
      }
    }
  });

  // Gráfico 2: Ação 20VS 10 anos + PLOA 2027 (SIOP SPARQL oficial)
  new Chart(document.getElementById('chart20vs10y'), {
    type: 'line',
    data: {
      labels: ['2017', '2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025', '2026', '2027*'],
      datasets: [
        {
          label: 'PLOA Total (R$ mil)',
          data: vsPloa,
          borderColor: '#0284c7',
          backgroundColor: 'rgba(2, 132, 199, 0.1)',
          tension: 0.25,
          fill: false
        },
        {
          label: 'Empenhado Fonte 134 / 1066 (R$ mil)',
          data: vsEmp,
          borderColor: '#dc2626',
          backgroundColor: 'rgba(220, 38, 38, 0.12)',
          borderWidth: 3,
          tension: 0.25,
          fill: true
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: { beginAtZero: true, title: { display: true, text: 'R$ Mil' } }
      }
    }
  });

  // Gráfico 3: Funil 0Z00 vs Finalísticas (UO 53101, Fonte 1066)
  new Chart(document.getElementById('chartFunil0z00'), {
    type: 'bar',
    data: {
      labels: ['2023 (PLOA)', '2024 (PLOA)', '2025 (PLOA)', '2026 (LOA)', '2027 (PLOA)'],
      datasets: [
        {
          label: 'Reserva 0Z00 (R$ Milhões)',
          data: [72.32, 93.31, 107.59, 83.26, 86.77],
          backgroundColor: '#dc2626',
          borderRadius: 4
        },
        {
          label: 'Ações Finalísticas 20VR+20VS (R$ Milhões)',
          data: [12.00, 4.75, 1.26, 0.69, 0.21],
          backgroundColor: '#059669',
          borderRadius: 4
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { stacked: true },
        y: { stacked: true, beginAtZero: true, title: { display: true, text: 'R$ Milhões' } }
      }
    }
  });

  // Gráfico 4: Rateio Legal + DRU (2023-2026)
  new Chart(document.getElementById('chartRateioDru'), {
    type: 'bar',
    data: {
      labels: ['2023', '2024', '2025', '2026'],
      datasets: [
        { label: 'Estados/DF/Mun (1234)', data: [1606.31, 1830.16, 1947.96, 2105.59], backgroundColor: '#0369a1' },
        { label: 'ANA (1071)', data: [214.17, 244.02, 181.81, 196.52], backgroundColor: '#0d9488' },
        { label: 'FNDCT + MME', data: [124.93, 142.35, 106.06, 114.64], backgroundColor: '#6366f1' },
        { label: 'Fonte 1066 (PNRH)', data: [53.54, 61.01, 45.45, 49.13], backgroundColor: '#d97706' },
        { label: 'DRU (Fonte 1000)', data: [0, 0, 142.85, 154.41], backgroundColor: '#dc2626' }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { stacked: true },
        y: { stacked: true, beginAtZero: true, title: { display: true, text: 'R$ Milhões' } }
      }
    }
  });

  // Renderização da tabela discriminada do MME (Fonte 1053, UO 32101)
  window._mmeDetalhado = mmeDetalhado;
  renderMmeTable('all');

  // Gráfico MME 1: Comparativo de Execução Efetiva MME (1053) vs PNRH (1066)
  const elMmeComp = document.getElementById('chartMmeVs1066');
  if (elMmeComp) {
    new Chart(elMmeComp, {
      type: 'bar',
      data: {
        labels: mmeResumo.map(d => String(d.ano)),
        datasets: [
          {
            type: 'line',
            label: 'PLOA Idêntico (1053 e 1066)',
            data: mmeResumo.map(d => +(d.ploa_total / 1e6).toFixed(2)),
            borderColor: '#0f172a',
            borderDash: [6, 4],
            borderWidth: 2,
            tension: 0.2,
            fill: false
          },
          {
            label: 'Empenhado MME — Fonte 1053 (UO 32101)',
            data: mmeResumo.map(d => +(d.empenhado / 1e6).toFixed(2)),
            backgroundColor: '#7c3aed',
            borderRadius: 6
          },
          {
            label: 'Empenhado PNRH — Fonte 1066 (UO 53101)',
            data: [2.87, 3.40, 1.16, 0.69],
            backgroundColor: '#d97706',
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          y: { beginAtZero: true, title: { display: true, text: 'R$ Milhões' } }
        }
      }
    });
  }

  // Gráfico MME 2: Destinação Discriminada do MME na Fonte 1053 (PLOA 2023-2026)
  const elMmeAcoes = document.getElementById('chartMmeAcoes');
  if (elMmeAcoes) {
    new Chart(elMmeAcoes, {
      type: 'bar',
      data: {
        labels: mmeResumo.map(d => String(d.ano)),
        datasets: [
          { label: '00OE — Remuneração PPSA', data: mmeResumo.map(d => +(d.acao_00oe_ploa / 1e6).toFixed(2)), backgroundColor: '#7c3aed' },
          { label: '2000 — Administração da Unidade', data: mmeResumo.map(d => +(d.acao_2000_ploa / 1e6).toFixed(2)), backgroundColor: '#0369a1' },
          { label: '218T — Infraestrutura de TI', data: mmeResumo.map(d => +(d.acao_218t_ploa / 1e6).toFixed(2)), backgroundColor: '#0d9488' },
          { label: 'Outras Finalísticas (4887/4892/4897/etc.)', data: mmeResumo.map(d => +(d.outras_ploa / 1e6).toFixed(2)), backgroundColor: '#f59e0b' }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
          x: { stacked: true },
          y: { stacked: true, beginAtZero: true, title: { display: true, text: 'R$ Milhões (PLOA)' } }
        }
      }
    });
  }
});

function fmtBRL(v) {
  return Number(v || 0).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function renderMmeTable(yearFilter) {
  const tbody = document.getElementById('mmeDetailBody');
  if (!tbody) return;
  const rows = (window._mmeDetalhado || []).filter(r => yearFilter === 'all' || String(r.ano) === String(yearFilter));
  if (!rows.length) {
    tbody.innerHTML = '<tr><td colspan="9">Dados discriminados disponíveis via servidor HTTP (data/dados_consolidados.json ou data/fonte1053_mme_siop_2023_2026.csv).</td></tr>';
    return;
  }
  tbody.innerHTML = rows.map(r => {
    const is0z00 = r.acao === '0Z00';
    const is00oe = r.acao === '00OE';
    const badge = is0z00 ? '<span class="badge badge-amber">0Z00</span>' : (is00oe ? '<span class="badge badge-purple">00OE</span>' : `<code>${r.acao}</code>`);
    return `<tr>
      <td><strong>${r.ano}</strong></td>
      <td>${badge}</td>
      <td>${r.descricao_acao}</td>
      <td class="num">${fmtBRL(r.ploa_brl)}</td>
      <td class="num">${fmtBRL(r.dotacao_inicial_brl)}</td>
      <td class="num">${fmtBRL(r.dotacao_atual_brl)}</td>
      <td class="num"><strong>${fmtBRL(r.empenhado_brl)}</strong></td>
      <td class="num">${fmtBRL(r.liquidado_brl)}</td>
      <td class="num">${fmtBRL(r.pago_brl)}</td>
    </tr>`;
  }).join('');
}

function filterMmeTable(year) {
  document.querySelectorAll('.filter-btn[data-mme-year]').forEach(b => {
    b.classList.toggle('active', b.getAttribute('data-mme-year') === String(year));
  });
  renderMmeTable(year);
}
