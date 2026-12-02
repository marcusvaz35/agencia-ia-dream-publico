// Painel da Fábrica de Testes, à direita da TV do Segundo Cérebro.
// Lê fabrica-placar.json (gerado por ferramentas/fabrica-testes.py) a cada 10 s. Só mostra número real.
const STATUS = {
  'em teste': ['#fbbf24', 'EM TESTE'], vencedor: ['#34d399', 'VENCEDOR'],
  empate: ['#60a5fa', 'EMPATE'], 'sem conclusão': ['#fb923c', 'SEM CONCLUSÃO'],
};
const CORES = ['#a78bfa', '#ffb867', '#34d399'];
const CLIENTES = { 'eduardo-schroeder': 'Eduardo', marcus: 'Marcus' };
const FONTE = 'Inter, system-ui, sans-serif';
const br = (n) => String(n.toFixed(1)).replace('.', ',');

export function iniciarPainelFabrica({ canvas, textura }) {
  const g = canvas.getContext('2d');
  const W = canvas.width, H = canvas.height;
  let dados = null, assinatura = '', brilho = 0, ultimo = 0, progresso = 0;

  async function buscar() {
    try {
      const r = await fetch('/fabrica-placar.json', { cache: 'no-store' });
      if (!r.ok) throw new Error('sem placar');
      const d = await r.json();
      if (assinatura && assinatura !== d.atualizado) brilho = performance.now();
      assinatura = d.atualizado;
      dados = d;
    } catch { dados = { testes: [] }; }
  }
  buscar();
  setInterval(buscar, 10000);

  function linhas(texto, largura, max) {
    const saida = [];
    let atual = '';
    for (const p of texto.split(' ')) {
      const t = atual ? `${atual} ${p}` : p;
      if (g.measureText(t).width > largura && atual) { saida.push(atual); atual = p; } else atual = t;
    }
    if (atual) saida.push(atual);
    if (saida.length > max) { saida.length = max; saida[max - 1] = saida[max - 1].replace(/\s*\S*$/, '') + '…'; }
    return saida;
  }

  function cabecalho() {
    g.fillStyle = '#ffffff'; g.font = `800 34px ${FONTE}`; g.fillText('🧪 FÁBRICA DE TESTES', 28, 58);
  }

  function medidor(t, tempo) {
    const cx = W / 2, cy = 408, r = 94, ini = Math.PI * 0.75, arco = Math.PI * 1.5;
    const alvo = t.necessarios ? t.medidos / t.necessarios : 0;
    progresso += (alvo - progresso) * 0.12;
    g.lineCap = 'round'; g.lineWidth = 18;
    g.strokeStyle = 'rgba(148,163,184,0.18)'; g.beginPath(); g.arc(cx, cy, r, ini, ini + arco); g.stroke();
    if (progresso > 0.002) {
      g.strokeStyle = '#34d399'; g.beginPath(); g.arc(cx, cy, r, ini, ini + arco * progresso); g.stroke();
    }
    const a = ini + arco * progresso;
    g.fillStyle = `rgba(52,211,153,${0.35 + 0.3 * Math.sin(tempo * 3)})`;
    g.beginPath(); g.arc(cx + Math.cos(a) * r, cy + Math.sin(a) * r, 15, 0, 7); g.fill();
    g.fillStyle = '#ecfdf5'; g.beginPath(); g.arc(cx + Math.cos(a) * r, cy + Math.sin(a) * r, 7, 0, 7); g.fill();
    g.lineCap = 'butt'; g.textAlign = 'center';
    g.fillStyle = '#ffffff'; g.font = `800 60px ${FONTE}`; g.fillText(`${t.medidos}/${t.necessarios}`, cx, cy + 16);
    g.fillStyle = '#94a3b8'; g.font = `600 18px ${FONTE}`; g.fillText('posts medidos', cx, cy + 44);
    g.textAlign = 'left';
  }

  function variantes(t) {
    const maior = Math.max(0, ...t.variantes.map((v) => v.mediana || 0));
    const alturaCartao = t.variantes.length > 2 ? 62 : 86, minimo = dados?.minimo || 5;
    let y = 540;
    t.variantes.forEach((v, i) => {
      const cor = CORES[i % CORES.length], vence = t.vencedor === v.nome;
      g.fillStyle = vence ? 'rgba(52,211,153,0.14)' : 'rgba(148,163,184,0.08)';
      g.beginPath(); g.roundRect(24, y, W - 48, alturaCartao - 8, 10); g.fill();
      g.fillStyle = cor; g.font = `700 25px ${FONTE}`; g.fillText((vence ? '🏆 ' : '') + v.nome, 40, y + 31);
      g.textAlign = 'right'; g.fillStyle = '#cbd5e1'; g.font = `600 20px ${FONTE}`;
      g.fillText(v.mediana == null ? `${v.validos} de ${minimo} posts` : `${br(v.mediana)} por mil`, W - 40, y + 30);
      g.textAlign = 'left';
      if (alturaCartao > 70) {
        g.fillStyle = 'rgba(148,163,184,0.2)'; g.beginPath(); g.roundRect(40, y + 49, W - 80, 13, 6); g.fill();
        const f = v.mediana != null && maior > 0 ? v.mediana / maior : v.validos / minimo;
        if (f > 0) { g.fillStyle = cor; g.beginPath(); g.roundRect(40, y + 49, Math.max(13, (W - 80) * f), 13, 6); g.fill(); }
      }
      y += alturaCartao;
    });
  }

  function agenda(t, tempo) {
    const cal = t.calendario || [];
    if (!cal.length) return;
    const nomes = t.variantes.map((v) => v.nome);
    const n = cal.length, gap = 5, L = (W - 48 - gap * (n - 1)) / n, y = 746, h = 58;
    g.fillStyle = '#94a3b8'; g.font = `700 19px ${FONTE}`; g.fillText('CALENDÁRIO DO TESTE', 28, y - 13);
    cal.forEach((c, i) => {
      const x = 24 + i * (L + gap), cor = CORES[Math.max(0, nomes.indexOf(c.variante)) % CORES.length];
      const proxima = t.proxima && t.proxima.dia === c.dia;
      g.beginPath(); g.roundRect(x, y, L, h, 7);
      if (c.situacao === 'medido') { g.fillStyle = cor; g.fill(); }
      else if (c.situacao === 'perdido' || c.situacao === 'nao_contou') { g.fillStyle = 'rgba(239,68,68,0.3)'; g.fill(); }
      else {
        g.fillStyle = proxima ? `rgba(251,191,36,${0.14 + 0.12 * Math.sin(tempo * 4)})` : 'rgba(148,163,184,0.07)'; g.fill();
        g.lineWidth = proxima ? 3 : 2; g.strokeStyle = proxima ? '#fbbf24' : cor + '99';
        if (c.situacao === 'falta_texto') g.setLineDash([5, 4]);
        g.stroke(); g.setLineDash([]);
      }
      g.textAlign = 'center';
      g.fillStyle = c.situacao === 'medido' ? '#0b1020' : '#e2e8f0'; g.font = `800 20px ${FONTE}`;
      g.fillText(c.dia.slice(0, 2), x + L / 2, y + 27);
      g.font = `600 13px ${FONTE}`; g.fillStyle = c.situacao === 'medido' ? '#0b1020' : '#94a3b8';
      g.fillText(c.dia.slice(3), x + L / 2, y + 46);
      g.textAlign = 'left';
    });
  }

  function rodape(t) {
    const y = 850;
    g.fillStyle = 'rgba(148,163,184,0.25)'; g.fillRect(28, y - 24, W - 56, 2);
    if (t.status !== 'em teste') {
      g.fillStyle = '#e2e8f0'; g.font = `700 24px ${FONTE}`;
      g.fillText(t.vencedor ? `Vencedor: ${t.vencedor}` : 'Teste encerrado sem vencedor', 28, y + 16);
      return;
    }
    if (!t.proxima) {
      g.fillStyle = '#fbbf24'; g.font = `700 23px ${FONTE}`; g.fillText('Sem próxima leitura no calendário', 28, y + 16);
      return;
    }
    g.fillStyle = '#94a3b8'; g.font = `700 19px ${FONTE}`; g.fillText('PRÓXIMA LEITURA', 28, y + 6);
    g.fillStyle = '#ffffff'; g.font = `700 26px ${FONTE}`; g.fillText(t.proxima.medir, 28, y + 40);
    g.fillStyle = '#cbd5e1'; g.font = `500 21px ${FONTE}`;
    const texto = t.proxima.situacao === 'falta_texto' ? `${t.proxima.variante} · falta o texto` : `${t.proxima.variante} · ${t.proxima.texto}`;
    g.fillText(linhas(texto, W - 56, 1)[0], 28, y + 72);
  }

  function desenhar(tempo) {
    const agora = performance.now();
    if (agora - ultimo < 100) return; // 10 quadros por segundo bastam
    ultimo = agora;
    const fundo = g.createLinearGradient(0, 0, W, H);
    fundo.addColorStop(0, '#0b1020'); fundo.addColorStop(1, '#151b2e');
    g.fillStyle = fundo; g.fillRect(0, 0, W, H);
    g.textBaseline = 'alphabetic'; g.textAlign = 'left';
    cabecalho();

    const lista = dados?.testes || [];
    if (!lista.length) {
      g.fillStyle = '#94a3b8'; g.font = `500 26px ${FONTE}`;
      g.fillText(dados ? 'Nenhum teste em andamento' : 'Carregando o placar…', 28, 130);
      textura.needsUpdate = true; return;
    }
    const ativos = lista.filter((x) => x.status === 'em teste');
    const fila = ativos.length ? ativos : lista.slice(-1);
    const t = fila[Math.floor(tempo / 12) % fila.length];

    g.fillStyle = '#94a3b8'; g.font = `600 23px ${FONTE}`;
    g.fillText(`${t.id} · ${CLIENTES[t.cliente] || t.cliente}`, 28, 98);
    const [cor, rotulo] = STATUS[t.status] || ['#94a3b8', t.status.toUpperCase()];
    g.font = `800 20px ${FONTE}`;
    const lp = g.measureText(rotulo).width + 44;
    g.fillStyle = cor + '26'; g.beginPath(); g.roundRect(W - 28 - lp, 76, lp, 34, 17); g.fill();
    g.fillStyle = cor; g.globalAlpha = t.status === 'em teste' ? 0.6 + 0.4 * Math.sin(tempo * 3) : 1;
    g.beginPath(); g.arc(W - 28 - lp + 18, 93, 6, 0, 7); g.fill(); g.globalAlpha = 1;
    g.fillText(rotulo, W - 28 - lp + 32, 100);

    g.fillStyle = '#f1f5f9'; g.font = `600 26px ${FONTE}`;
    linhas(t.pergunta, W - 56, 4).forEach((ln, i) => g.fillText(ln, 28, 158 + i * 35));

    medidor(t, tempo);
    variantes(t);
    agenda(t, tempo);
    rodape(t);

    if (brilho && agora - brilho < 4000) { // número novo chegou
      g.fillStyle = `rgba(52,211,153,${0.2 * (1 - (agora - brilho) / 4000)})`; g.fillRect(0, 0, W, H);
    }
    textura.needsUpdate = true;
  }
  return { desenhar };
}
