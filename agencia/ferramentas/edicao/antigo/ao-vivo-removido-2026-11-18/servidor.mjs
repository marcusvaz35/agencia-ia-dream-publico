// Painel "Estúdio de edição ao vivo" — lê o estado REAL do vídeo (_CLAUDE/projeto.json + eventos.jsonl) e serve a página.
// Uso: node ferramentas/edicao/ao-vivo/servidor.mjs   →   http://localhost:5180   (só 127.0.0.1)
// A pasta em edição vem de ferramentas/edicao/ao-vivo/atual.json ({"pasta": "..."}), escrita por abrir.sh / rapido.py.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const PORTA = Number(process.env.PORT) || 5180;
const ler = (f, pad = null) => { try { return fs.readFileSync(f, 'utf8'); } catch { return pad; } };
const lerJson = (f, pad = null) => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return pad; } };

function estado(pastaPedida) {
  const atual = lerJson(path.join(AQUI, 'atual.json'), {});
  const pasta = pastaPedida || atual.pasta;
  if (!pasta) return { semProjeto: true };
  const C = path.join(pasta, '_CLAUDE');
  const projeto = lerJson(path.join(C, 'projeto.json'));
  if (!projeto) return { semProjeto: true, pasta };
  const evTxt = ler(path.join(C, 'eventos.jsonl'), '');
  const eventos = evTxt.split('\n').filter(Boolean).slice(-80).map((l) => { try { return JSON.parse(l); } catch { return null; } }).filter(Boolean);
  const plano = lerJson(path.join(C, 'plano-carro.json'));
  const pal = plano ? plano.palavras.map((p) => ({ i: p.i, t: p.texto, a: p.ini, b: p.fim, c: p.cortar ? 1 : 0 })) : [];
  const frases = ler(path.join(C, 'transcricao', 'frases.txt'), '');
  const rdir = path.join(pasta, 'Renders');
  let renders = [];
  try {
    renders = fs.readdirSync(rdir).filter((n) => !n.startsWith('._') && /\.(mp4|mov)$/i.test(n)).map((n) => {
      const s = fs.statSync(path.join(rdir, n)); return { n, mb: Math.round(s.size / 1e5) / 10, m: s.mtimeMs };
    }).sort((x, y) => y.m - x.m);
  } catch { /* sem pasta Renders ainda */ }
  return {
    agora: Date.now() / 1000, pasta, projeto,
    plano: plano ? { gancho: plano.gancho, headline: plano.headline } : null, palavras: pal, frases, eventos, renders,
  };
}

const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css' };
// Agentes REAIS: o servidor do escritório 3D (porta 5173) lê os ganchos do Claude Code e sabe quem está trabalhando.
const NOMES = lerJson(path.join(AQUI, '../../../escritorio/nomes-agentes.json'), {});
async function agentes() {
  try {
    const r = await fetch('http://127.0.0.1:5173/estado', { signal: AbortSignal.timeout(900) });
    const j = await r.json();
    const agora = Date.now();
    return Object.entries(j.agentes || {})
      .filter(([, a]) => a.status === 'trabalhando' || (a.fim && agora - a.fim < 20 * 60 * 1000))
      .map(([slug, a]) => ({
        slug, nome: (NOMES[slug] && (NOMES[slug].apelido || NOMES[slug].nome)) || slug, status: a.status, tarefa: a.tarefa || '',
        desde: a.inicio || a.desde, fim: a.fim || null, progresso: a.progresso || null, esperadoMs: a.esperadoMs || null,
      })).sort((x, y) => (x.status === 'trabalhando' ? 0 : 1) - (y.status === 'trabalhando' ? 0 : 1) || (y.desde - x.desde));
  } catch { return null; } // escritório desligado
}

const servidor = http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x');
  if (u.pathname === '/api/estado') {
    res.writeHead(200, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' });
    const e = estado(u.searchParams.get('pasta'));
    e.agentes = await agentes();
    return res.end(JSON.stringify(e));
  }
  if (u.pathname === '/api/video') {
    // serve o arquivo final/prévia de dentro de Renders/ da pasta em edição (só leitura)
    const atual = lerJson(path.join(AQUI, 'atual.json'), {});
    const f = path.join(atual.pasta || '/nada', 'Renders', path.basename(u.searchParams.get('n') || ''));
    if (!fs.existsSync(f)) { res.writeHead(404); return res.end('não achei'); }
    const st = fs.statSync(f);
    const r = req.headers.range;
    if (r) {
      const [a, b] = r.replace('bytes=', '').split('-'); const ini = Number(a), fim = b ? Number(b) : st.size - 1;
      res.writeHead(206, { 'content-type': 'video/mp4', 'content-range': `bytes ${ini}-${fim}/${st.size}`, 'accept-ranges': 'bytes', 'content-length': fim - ini + 1 });
      return fs.createReadStream(f, { start: ini, end: fim }).pipe(res);
    }
    res.writeHead(200, { 'content-type': 'video/mp4', 'content-length': st.size, 'accept-ranges': 'bytes' });
    return fs.createReadStream(f).pipe(res);
  }
  const arq = path.join(AQUI, u.pathname === '/' ? 'painel.html' : path.basename(u.pathname));
  if (!fs.existsSync(arq)) { res.writeHead(404); return res.end('não achei'); }
  res.writeHead(200, { 'content-type': MIME[path.extname(arq)] || 'application/octet-stream' });
  fs.createReadStream(arq).pipe(res);
});
servidor.listen(PORTA, '127.0.0.1', () => console.log(`Estúdio de edição ao vivo em http://localhost:${PORTA}`));
