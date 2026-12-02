// Servidor local do Escritório 3D.
// Lê os agentes de .claude/agents a cada carregamento da página,
// então qualquer agente novo ou editado aparece ao recarregar.
// Uso: node escritorio/servidor.mjs   →   http://localhost:5173
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = path.resolve(AQUI, '..');
const PORTA = Number(process.env.PORT) || 5173;

const visivel = (nome) => !nome.startsWith('.'); // ignora ._arquivos do macOS e ocultos

function lerAgentes() {
  const dir = path.join(RAIZ, '.claude', 'agents');
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir)
    .filter((f) => f.endsWith('.md') && visivel(f))
    .sort()
    .map((f) => {
      const txt = fs.readFileSync(path.join(dir, f), 'utf8').replace(/\r\n/g, '\n');
      const m = txt.match(/^---\n([\s\S]*?)\n---\n?([\s\S]*)$/);
      const fm = {};
      let corpo = txt;
      if (m) {
        for (const linha of m[1].split('\n')) {
          const i = linha.indexOf(':');
          if (i > 0) fm[linha.slice(0, i).trim()] = linha.slice(i + 1).trim();
        }
        corpo = m[2].trim();
      }
      return {
        arquivo: `.claude/agents/${f}`,
        slug: fm.name || f.replace(/\.md$/, ''),
        descricao: fm.description || '',
        ferramentas: fm.tools || 'todas',
        corpo,
      };
    });
}

function contarArquivos(dir) {
  if (!fs.existsSync(dir)) return 0;
  let n = 0;
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (!visivel(e.name)) continue;
    n += e.isDirectory() ? contarArquivos(path.join(dir, e.name)) : 1;
  }
  return n;
}

function camposAPreencher() {
  try {
    const t = fs.readFileSync(path.join(RAIZ, 'PROJETO.md'), 'utf8');
    return (t.match(/\[A PREENCHER/g) || []).length;
  } catch {
    return null;
  }
}

function dadosJs() {
  const dados = {
    agentes: lerAgentes(),
    camposAPreencher: camposAPreencher(),
    entregas: contarArquivos(path.join(RAIZ, 'entregas')),
    geradoEm: new Date().toISOString(),
  };
  return `window.DADOS_ESCRITORIO = ${JSON.stringify(dados)};\n`;
}

// ---------- Status ao vivo (vem dos ganchos em .claude/settings.json) ----------
const ARQ_EVENTOS = process.env.EVENTOS_ARQ || path.join(AQUI, 'eventos.jsonl'); // EVENTOS_ARQ: só para testes
const GERENTE = 'gerente-geral';

function lerEventos() {
  if (!fs.existsSync(ARQ_EVENTOS)) return null;
  let linhas = fs.readFileSync(ARQ_EVENTOS, 'utf8').split('\n').filter(Boolean);
  if (linhas.length > 3000) { // não deixa o arquivo crescer para sempre
    linhas = linhas.slice(-1500);
    fs.writeFileSync(ARQ_EVENTOS, linhas.join('\n') + '\n');
  }
  return linhas.map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
}

// ---- Progresso: duração esperada a partir das execuções passadas ----
const DUR_PADRAO = { [GERENTE]: 5 * 60 * 1000, _outros: 10 * 60 * 1000 }; // sem histórico (ESTIMATIVA)
const MAX_TAREFA = 2 * 60 * 60 * 1000; // sem "terminou" depois de 2 h = evento velho, descarta
const MIN_TAREFA = 5 * 1000;           // menos de 5 s não é uma execução de verdade
function mediana(v) { const s = [...v].sort((a, b) => a - b), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; }
function duracaoEsperada(slug, hist) {
  let v = (hist[slug] || []).slice(-20);
  if (v.length >= 2) { // tira outliers: muito mais longas ou curtas que a mediana
    const m = mediana(v);
    const f = v.filter((x) => x <= m * 3 && x >= m / 5);
    if (f.length) v = f;
  }
  if (v.length) return { ms: Math.round(mediana(v)), amostras: v.length, fonte: 'historico' };
  return { ms: slug === GERENTE ? DUR_PADRAO[GERENTE] : DUR_PADRAO._outros, amostras: 0, fonte: 'padrao' };
}

function estado() {
  const eventos = lerEventos();
  if (!eventos) return { conectado: false, agentes: {}, feed: [], concluidasHoje: 0 };
  const agentes = {};       // slug -> { status, desde, tarefa, inicio, progresso, fim }
  const tarefaPedida = {};  // slug -> última descrição pedida
  const agenteDoId = {};    // agent_id -> slug
  const hist = {};          // slug -> durações (ms) de execuções passadas
  const feed = [];
  const hoje = new Date(); hoje.setHours(0, 0, 0, 0);
  let concluidasHoje = 0;
  // novoTrabalho: reinicia o relógio e o progresso (nova tarefa)
  const marcar = (slug, status, t, tarefa, novoTrabalho) => {
    const ant = agentes[slug] || {};
    const a = { status, desde: t, tarefa: tarefa ?? ant.tarefa ?? '', inicio: ant.inicio ?? null, progresso: ant.progresso ?? null, fim: ant.fim ?? null, iniciou: ant.iniciou || false };
    if (status === 'trabalhando' && (novoTrabalho || ant.status !== 'trabalhando')) { a.inicio = t; a.progresso = null; a.fim = null; a.iniciou = false; }
    if (status === 'concluido') {
      a.fim = t;
      if (ant.status === 'trabalhando' && ant.inicio != null) { // par início → fim entra no histórico
        const d = t - ant.inicio;
        if (d >= MIN_TAREFA && d <= MAX_TAREFA) (hist[slug] ||= []).push(d);
      }
    }
    agentes[slug] = a;
  };

  for (const e of eventos) {
    switch (e.ev) {
      case 'UserPromptSubmit':
        marcar(GERENTE, 'trabalhando', e.t, e.desc, true);
        feed.push({ t: e.t, agente: GERENTE, texto: `Recebeu um pedido: “${e.desc}”` });
        break;
      case 'Stop':
        if (agentes[GERENTE]?.status === 'trabalhando') {
          marcar(GERENTE, 'concluido', e.t);
          feed.push({ t: e.t, agente: GERENTE, texto: 'Respondeu ao CEO' });
        }
        break;
      case 'PreToolUse':
        if (!e.agente) break;
        tarefaPedida[e.agente] = e.desc;
        // se o agente já estava numa tarefa que começou de fato, esta é uma NOVA tarefa: reinicia o anel
        marcar(e.agente, 'trabalhando', e.t, e.desc, agentes[e.agente]?.status === 'trabalhando' && agentes[e.agente]?.iniciou);
        feed.push({ t: e.t, agente: GERENTE, para: e.agente, texto: `Passou uma tarefa: “${e.desc}”` });
        break;
      case 'VideoPronto':
        marcar('editor-de-video', 'concluido', e.t, `Vídeo pronto: ${e.desc}`);
        feed.push({ t: e.t, agente: 'editor-de-video', texto: `🎬 Vídeo pronto para aprovar: ${e.desc} (VIDEOS-PRONTOS)` });
        break;
      case 'SubagentStart':
        if (e.id && e.agente) agenteDoId[e.id] = e.agente;
        if (e.agente) {
          const novo = agentes[e.agente]?.status === 'trabalhando' && agentes[e.agente]?.iniciou;
          marcar(e.agente, 'trabalhando', e.t, tarefaPedida[e.agente], novo);
          agentes[e.agente].iniciou = true;
        }
        break;
      case 'SubagentStop': {
        let slug = e.agente || agenteDoId[e.id];
        if (!slug) { // sem nome no evento: fecha o trabalho mais antigo em aberto
          const abertos = Object.entries(agentes).filter(([s, a]) => s !== GERENTE && a.status === 'trabalhando').sort((a, b) => a[1].desde - b[1].desde);
          slug = abertos[0]?.[0];
        }
        if (!slug) break;
        marcar(slug, 'concluido', e.t); // "terminou" sem "início": inicio fica nulo e a página não mostra anel
        if (e.t >= hoje.getTime()) concluidasHoje++;
        feed.push({ t: e.t, agente: slug, texto: `Terminou: “${agentes[slug].tarefa || 'tarefa'}”` });
        break;
      }
      case 'Progresso': { // vem de escritorio/progresso.mjs (PROGRESSO REAL por etapas)
        if (!e.agente) break;
        const ant = agentes[e.agente];
        // relatório de etapa de quem não estava trabalhando começa o trabalho; logo após "terminou" (3 s) é ignorado
        if (ant?.status === 'concluido' && e.t - ant.fim < 3000) break;
        if (!ant || ant.status !== 'trabalhando') marcar(e.agente, 'trabalhando', e.t, tarefaPedida[e.agente]);
        agentes[e.agente].progresso = { feito: e.feito ?? null, total: e.total ?? null, pct: Math.max(0, Math.min(100, Number(e.pct) || 0)), etapa: e.etapa || '', atualizadoEm: e.t };
        break;
      }
    }
  }
  const agora = Date.now();
  for (const [slug, a] of Object.entries(agentes)) {
    if (a.status === 'trabalhando' && agora - a.inicio > MAX_TAREFA) { // evento velho sem "terminou": zera
      a.status = 'parado'; a.inicio = null; a.progresso = null; a.fim = null;
    }
    delete a.iniciou;
    a.esperadoMs = null;
    if (a.status === 'trabalhando') {
      const d = duracaoEsperada(slug, hist);
      a.esperadoMs = d.ms; a.amostras = d.amostras; a.fonteEsperado = d.fonte;
    }
  }
  return { conectado: true, agentes, feed: feed.slice(-40).reverse(), concluidasHoje, agora };
}

// ---- Segundo Cérebro (cofre do Obsidian) para a TV da Sala do Gerente ----
function cerebro() {
  const base = path.join(process.env.HOME || '', '.segundo-cerebro');
  let vault;
  try { vault = JSON.parse(fs.readFileSync(path.join(base, 'config.json'), 'utf8')).vault; } catch { return { ativo: false }; }
  const notas = [];
  const andar = (dir) => {
    let itens = [];
    try { itens = fs.readdirSync(dir, { withFileTypes: true }); } catch { return; }
    for (const it of itens) {
      if (it.name.startsWith('.') || it.name.startsWith('_indice') || it.name === '99-Sistema' || it.name === '00-INDICE.md') continue;
      const p = path.join(dir, it.name);
      if (it.isDirectory()) andar(p);
      else if (it.name.endsWith('.md')) {
        const txt = fs.readFileSync(p, 'utf8');
        const links = [...txt.matchAll(/\[\[([^\]|#]+)/g)].map((m) => m[1].trim());
        notas.push({ t: it.name.slice(0, -3), pasta: path.relative(vault, dir).split(path.sep)[0] || '', m: fs.statSync(p).mtimeMs, links });
      }
    }
  };
  andar(vault);
  const nomes = new Set(notas.map((n) => n.t));
  const arestas = [];
  notas.forEach((n, i) => n.links.forEach((l) => { const j = notas.findIndex((o) => o.t === l); if (j >= 0 && j !== i) arestas.push([i, j]); }));
  const contagem = {};
  for (const n of notas) contagem[n.pasta] = (contagem[n.pasta] || 0) + 1;
  let log = [];
  try { log = fs.readFileSync(path.join(base, 'registro.log'), 'utf8').trim().split('\n').slice(-8).reverse(); } catch {}
  return {
    ativo: true, total: notas.length, contagem, log,
    nos: notas.map((n) => ({ t: n.t, pasta: n.pasta, m: n.m })), arestas, nomes: nomes.size,
    recentes: [...notas].sort((a, b) => b.m - a.m).slice(0, 6).map((n) => ({ t: n.t, pasta: n.pasta, m: n.m })),
    agora: Date.now(),
  };
}

const TIPOS = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.gltf': 'model/gltf+json',
  '.bin': 'application/octet-stream',
};

const servidor = http.createServer((req, res) => {
  const url = decodeURIComponent((req.url || '/').split('?')[0]);
  if (url === '/dados.js') {
    res.writeHead(200, { 'Content-Type': TIPOS['.js'], 'Cache-Control': 'no-store' });
    return res.end(dadosJs());
  }
  if (url === '/estado') {
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
    return res.end(JSON.stringify(estado()));
  }
  if (url === '/cerebro') {
    res.writeHead(200, { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' });
    return res.end(JSON.stringify(cerebro()));
  }
  const rel = url === '/' ? 'index.html' : url.replace(/^\/+/, '');
  const arq = path.resolve(AQUI, rel);
  if (!arq.startsWith(AQUI + path.sep) || !fs.existsSync(arq) || fs.statSync(arq).isDirectory()) {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' });
    return res.end('Não encontrado');
  }
  res.writeHead(200, { 'Content-Type': TIPOS[path.extname(arq)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
  fs.createReadStream(arq).pipe(res);
});
servidor.listen(PORTA, '127.0.0.1', () => {
  console.log(`Escritório 3D rodando em http://localhost:${PORTA}`);
});
// Tailscale (14/11/2026): escuta TAMBÉM no IP da rede privada Tailscale (100.64.0.0/10), nunca em 0.0.0.0,
// para a TV/celular/computador do CEO abrirem http://<IP-tailscale>:5173 sem expor o escritório à rede do Wi-Fi nem à internet.
// O servidor é somente leitura (arquivos estáticos + /estado).
import('node:os').then((os) => {
  const ips = Object.values(os.networkInterfaces()).flat().filter((i) => i && i.family === 'IPv4'
    && /^100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\./.test(i.address)).map((i) => i.address);
  for (const ip of ips) {
    const extra = http.createServer(servidor.listeners('request')[0]);
    extra.on('error', (e) => console.log('Tailscale: não foi possível escutar em', ip, e.code));
    extra.listen(PORTA, ip, () => console.log(`Escritório 3D (Tailscale) em http://${ip}:${PORTA}`));
  }
});
