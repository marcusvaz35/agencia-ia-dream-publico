import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { criarMundo, SALAS } from './mundo.js';
import { carregarModelos, criarPersonagem, posar } from './personagem.js';
import { iniciarTvCerebro } from './cerebro-tv.js';

const DADOS = window.DADOS_ESCRITORIO || { agentes: [], camposAPreencher: null, entregas: 0 };

// ---------- Quem é quem, onde senta e o que aparece no balão ----------
const PERFIL = {
  'gerente-geral':          { nome: 'Gerente-Geral',          cor: '#f59e0b', sala: 'gerencia',  icone: '📋' },
  'editor-viral-podcast':   { nome: 'Editor Viral de Podcasts', cor: '#22c55e', sala: 'trabalho',  icone: '🎙️' },
  desenvolvedor:            { nome: 'Desenvolvedor',          cor: '#3b82f6', sala: 'trabalho',  icone: '💻' },
  'web-designer':           { nome: 'Web Designer',           cor: '#ec4899', sala: 'trabalho',  icone: '🎨' },
  copywriter:               { nome: 'Copywriter',             cor: '#a855f7', sala: 'trabalho',  icone: '✍️' },
  'especialista-instagram': { nome: 'Especialista Instagram', cor: '#f43f5e', sala: 'trabalho',  icone: '📱' },
  'social-media':           { nome: 'Social Media',           cor: '#fb7185', sala: 'trabalho',  icone: '🗓️' },
  'editor-de-video':        { nome: 'Editor de Vídeo',        cor: '#d946ef', sala: 'trabalho',  icone: '🎬' },
  'especialista-frases':    { nome: 'Especialista em Frases', cor: '#14b8a6', sala: 'trabalho',  icone: '✨' },
  'dev-seguranca':          { nome: 'Dev Segurança',          cor: '#ef4444', sala: 'trabalho',  icone: '🛡️' },
  'gestor-de-trafego':      { nome: 'Gestor de Tráfego',      cor: '#0ea5e9', sala: 'comercial', icone: '📣' },
  vendedor:                 { nome: 'Vendedor',               cor: '#f97316', sala: 'comercial', icone: '🤝' },
  atendente:                { nome: 'Atendente',              cor: '#84cc16', sala: 'comercial', icone: '💬' },
  contador:                 { nome: 'Contador',               cor: '#eab308', sala: 'comercial', icone: '🧮' },
  analista:                 { nome: 'Analista',               cor: '#6366f1', sala: 'comercial', icone: '📊' },
};
const ORDEM = Object.keys(PERFIL);

// mesas (x, z); o agente senta atrás da mesa, olhando para +z
const MESAS = {
  gerencia: [[-14, -9]],
  trabalho: [[-4.5, -10.5], [0.5, -10.5], [5.5, -10.5], [10.5, -10.5], [15.5, -10.5],
             [-4.5, -5], [0.5, -5], [5.5, -5], [10.5, -5], [15.5, -5]],
  comercial: [[10.5, 4], [14, 4], [17.5, 4], [10.5, 9.5], [14, 9.5], [17.5, 9.5]],
};

// ---------- Renderização ----------
const cont = document.getElementById('cena');
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
cont.appendChild(renderer.domElement);

const rotulos = new CSS2DRenderer();
rotulos.setSize(innerWidth, innerHeight);
rotulos.domElement.className = 'rotulos';
cont.appendChild(rotulos.domElement);

const mundo = criarMundo();
const cena = mundo.cena;
const colisores = mundo.colisores;
const tvCerebro = iniciarTvCerebro(mundo.telaCerebro);

const camera = new THREE.PerspectiveCamera(38, innerWidth / innerHeight, 0.1, 400);
// no computador o painel esquerdo cobre parte da tela, então a câmera mira um pouco à esquerda
const DX = innerWidth > 860 ? -7 : 0;
const LONGE = innerWidth / innerHeight < 1 ? 1.9 : 1; // celular em pé: afasta para caber o prédio todo
const VISTA_GERAL = { pos: new THREE.Vector3(DX + 4, 36 * LONGE, 40 * LONGE), alvo: new THREE.Vector3(DX, 0, 2) };
camera.position.copy(VISTA_GERAL.pos);

const controles = new OrbitControls(camera, renderer.domElement);
controles.target.copy(VISTA_GERAL.alvo);
controles.enableDamping = true;
controles.maxPolarAngle = Math.PI * 0.44;
controles.minDistance = 3;
controles.maxDistance = 110;

// dia ou noite (lembra a escolha neste navegador)
let noite = false;
try { noite = localStorage.getItem('escritorio-noite') === '1'; } catch {}
function aplicarLuz() {
  mundo.definirNoite(noite);
  document.getElementById('btnLuz').textContent = noite ? '☀️' : '🌙';
  document.getElementById('btnLuz').title = noite ? 'Mudar para dia' : 'Mudar para noite';
}
aplicarLuz();
document.getElementById('btnLuz').onclick = () => {
  noite = !noite;
  try { localStorage.setItem('escritorio-noite', noite ? '1' : '0'); } catch {}
  aplicarLuz();
};

// ---------- Agentes ----------
const agentes = [];
const clicaveis = [];
function iniciais(nome) {
  return nome.split(/[\s-]+/).filter(Boolean).slice(0, 2).map((p) => p[0].toUpperCase()).join('');
}

const vagas = { gerencia: [...MESAS.gerencia], trabalho: [...MESAS.trabalho], comercial: [...MESAS.comercial] };
const vagasLounge = [[-6.5, 7.5], [-5.2, 7.5], [5.2, 7.5], [6.5, 7.5], [0, 7.5]];
const listaDados = [...DADOS.agentes].sort((a, b) => {
  const ia = ORDEM.indexOf(a.slug), ib = ORDEM.indexOf(b.slug);
  return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
});

document.getElementById('resumoEquipe').textContent = 'carregando personagens…';
await carregarModelos();

listaDados.forEach((dados, i) => {
  const perfil = PERFIL[dados.slug] || { nome: dados.slug, cor: '#94a3b8', sala: 'lounge', icone: '💡' };
  let x, z, sala = perfil.sala;
  const vaga = vagas[sala]?.shift();
  if (vaga) { [x, z] = vaga; mundo.mesa(x, z, true, perfil.cor); z -= 0.8; }
  else { sala = 'lounge'; [x, z] = vagasLounge.shift() || [0, 7]; mundo.cadeiraEscritorio(x, z, 0, '#64748b'); }

  const g = new THREE.Group(); // suporte fixo no chão (o corpo desce para sentar)
  g.position.set(x, 0, z);
  cena.add(g);
  const p = criarPersonagem(dados.slug, i + 1);
  g.add(p.raiz);
  p.partes.forEach((m) => { m.userData.slug = dados.slug; clicaveis.push(m); });

  const anel = new THREE.Mesh(new THREE.RingGeometry(0.5, 0.64, 40), new THREE.MeshBasicMaterial({ color: perfil.cor, transparent: true, opacity: 0.9 }));
  anel.rotation.x = -Math.PI / 2;
  anel.position.y = 0.035;
  anel.visible = false;
  g.add(anel);

  const tag = document.createElement('div');
  tag.className = 'tag-agente';
  const bolha = document.createElement('div');
  bolha.className = 'bolha oculto';
  const el = document.createElement('button');
  el.className = 'rotulo';
  el.title = perfil.nome;
  el.innerHTML = `<span class="pt" style="background:${perfil.cor}"></span><span class="txt">${esc(perfil.nome)} <em>· parado</em></span>`;
  const rotuloEm = el.querySelector('em');
  el.addEventListener('click', (e) => { e.stopPropagation(); selecionar(dados.slug, true); });
  bolha.addEventListener('click', (e) => { e.stopPropagation(); selecionar(dados.slug, true); });
  tag.append(bolha, el);
  const rot = new CSS2DObject(tag);
  rot.position.set(0, 1.75, 0);
  g.add(rot);

  agentes.push({ dados, perfil, sala, grupo: g, p, anel, rotulo: el, rotuloEm, bolha, rotObj: rot, fase: i * 1.7, status: 'parado', tarefa: '' });
});
// mesas vazias com cadeira
for (const k of Object.keys(vagas)) for (const [x, z] of vagas[k]) mundo.mesa(x, z, true);

// ---------- Interface ----------
function esc(s) { return String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])); }
function md(t) {
  const inl = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/`([^`]+)`/g, '<code>$1</code>');
  let html = '', lista = null;
  for (const linha of t.split('\n')) {
    const l = linha.trimEnd();
    const m = l.match(/^\s*([-*]|\d+\.)\s+(.*)$/);
    if (m) {
      const tipo = /\d/.test(m[1]) ? 'ol' : 'ul';
      if (lista !== tipo) { if (lista) html += `</${lista}>`; html += `<${tipo}>`; lista = tipo; }
      html += `<li>${inl(m[2])}</li>`;
      continue;
    }
    if (lista) { html += `</${lista}>`; lista = null; }
    const h = l.match(/^#{1,6}\s+(.*)$/);
    if (h) html += `<h4>${inl(h[1])}</h4>`;
    else if (l.trim()) html += `<p>${inl(l)}</p>`;
  }
  if (lista) html += `</${lista}>`;
  return html;
}

const $ = (id) => document.getElementById(id);
$('resumoEquipe').textContent = `${agentes.length} agentes`;
$('sAgentes').textContent = agentes.length;
$('sEntregas').textContent = DADOS.entregas;
const campos = DADOS.camposAPreencher;
$('sFicha').textContent = campos == null ? 'sem ficha' : campos === 0 ? 'Completa' : `${campos} campos`;
if (campos) $('sFicha').style.color = '#fbbf24';
if (campos) $('sFicha').title = 'Campos ainda "[A PREENCHER]" em PROJETO.md';

const lista = $('lista');
for (const a of agentes) {
  const li = document.createElement('li');
  li.innerHTML = `<button data-slug="${esc(a.dados.slug)}">
      <span class="av" style="background:${a.perfil.cor}">${esc(iniciais(a.perfil.nome))}</span>
      <span class="nome"><b>${esc(a.perfil.nome)}</b><small>${esc(SALAS[a.sala].nome)}</small></span>
      <span class="status"><span class="pt cinza"></span>Parado</span></button>`;
  li.firstElementChild.addEventListener('click', () => { selecionar(a.dados.slug, true); fecharPainelCelular(); });
  a.chip = li.querySelector('.status');
  lista.appendChild(li);
}

const EXEMPLOS = ['Cortar o podcast novo em vídeos virais', 'Calcular preço, custo e margem', 'Criar a página de vendas', 'Montar 5 ideias de Reels para esta semana'];
for (const ex of EXEMPLOS) {
  const b = document.createElement('button');
  b.textContent = ex;
  b.onclick = () => { $('tarefa').value = ex; $('tarefa').focus(); };
  $('chips').appendChild(b);
}
function toast(msg) {
  const t = $('toast');
  t.textContent = msg;
  t.classList.remove('oculto');
  clearTimeout(toast.t);
  toast.t = setTimeout(() => t.classList.add('oculto'), 2600);
}
$('btnCopiar').onclick = async () => {
  const txt = $('tarefa').value.trim();
  if (!txt) { $('tarefa').focus(); return toast('Escreva o pedido primeiro'); }
  try { await navigator.clipboard.writeText(txt); }
  catch { const ta = $('tarefa'); ta.select(); document.execCommand('copy'); }
  toast('Copiado! Cole no chat do Claude Code.');
};

// salas
const nav = $('salas');
const botoesSala = {};
for (const [id, s] of [['geral', { nome: 'Tudo' }], ...Object.entries(SALAS)]) {
  const b = document.createElement('button');
  b.textContent = s.nome;
  b.onclick = () => irParaSala(id);
  nav.appendChild(b);
  botoesSala[id] = b;
}
botoesSala.geral.classList.add('on');
function marcarSala(id) { for (const [k, b] of Object.entries(botoesSala)) b.classList.toggle('on', k === id); }
function irParaSala(id) {
  if (modo === 'andar') trocarModo('geral', false);
  marcarSala(id);
  if (id === 'geral') return voar(VISTA_GERAL.pos, VISTA_GERAL.alvo);
  const s = SALAS[id];
  const c = new THREE.Vector3((s.x0 + s.x1) / 2, 0, (s.z0 + s.z1) / 2);
  const tam = Math.max(s.x1 - s.x0, s.z1 - s.z0);
  voar(c.clone().add(new THREE.Vector3(tam * 0.3, tam * 0.55, tam * 0.8)), c.clone().add(new THREE.Vector3(0, 0.6, -tam * 0.05)));
}

// painel de detalhe
let selecionado = null;
function selecionar(slug, mover) {
  const a = agentes.find((x) => x.dados.slug === slug);
  if (!a) return;
  selecionado = a;
  for (const x of agentes) {
    x.anel.visible = x === a;
    x.rotulo.classList.toggle('on', x === a);
  }
  lista.querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.slug === slug));
  const d = a.dados;
  $('dir').innerHTML = `
    <div class="det-topo">
      <span class="av" style="background:${a.perfil.cor}">${esc(iniciais(a.perfil.nome))}</span>
      <div><h2>${esc(a.perfil.nome)}</h2><code>${esc(d.arquivo)}</code></div>
      <button class="fechar" id="fecharDet" aria-label="Fechar">✕</button>
    </div>
    <div class="det-linha">
      ${chipHtml(a)}
      <span class="status">${esc(SALAS[a.sala].nome)}</span>
      <span class="status">Ferramentas: ${esc(d.ferramentas)}</span>
    </div>
    <div class="det-desc">${esc(d.descricao)}</div>
    <button class="primario" id="pedirAgente">Pedir uma tarefa a este agente</button>
    <div class="det-corpo">${md(d.corpo)}</div>`;
  $('dir').classList.remove('oculto');
  $('dir').scrollTop = 0;
  $('fecharDet').onclick = desselecionar;
  $('pedirAgente').onclick = () => {
    $('tarefa').value = `Chama o ${d.slug} para: `;
    abrirPainelCelular();
    $('tarefa').focus();
  };
  if (mover && modo === 'geral') {
    const p = a.grupo.position;
    voar(new THREE.Vector3(p.x + 2.6, 2.9, p.z + 2.6), new THREE.Vector3(p.x, 1.35, p.z + 0.1));
    marcarSala(a.sala);
  }
}
function desselecionar() {
  selecionado = null;
  for (const x of agentes) { x.anel.visible = false; x.rotulo.classList.remove('on'); }
  lista.querySelectorAll('button').forEach((b) => b.classList.remove('on'));
  $('dir').classList.add('oculto');
}

// ---------- Status ao vivo ----------
const ROTULO_STATUS = { trabalhando: 'trabalhando', concluido: 'concluiu', parado: 'parado' };
const COR_PONTO = { trabalhando: 'verde', concluido: 'azul', parado: 'cinza' };
const CONCLUIDO_POR = 10 * 60 * 1000; // "concluiu" fica visível por 10 minutos
function chipHtml(a) {
  const tarefa = a.status !== 'parado' && a.tarefa ? ` · ${esc(a.tarefa.slice(0, 60))}` : '';
  return `<span class="status ${a.status}" id="detStatus"><span class="pt ${COR_PONTO[a.status]}"></span>${ROTULO_STATUS[a.status][0].toUpperCase() + ROTULO_STATUS[a.status].slice(1)}${tarefa}</span>`;
}
const porSlug = Object.fromEntries(agentes.map((a) => [a.dados.slug, a]));
const nomeDe = (slug) => porSlug[slug]?.perfil.nome || slug;
const corDe = (slug) => porSlug[slug]?.perfil.cor || '#6b7280';
const hora = (t) => new Date(t).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });

function aplicarEstado(est) {
  const vivo = $('sVivo');
  vivo.textContent = est.conectado ? 'Conectado' : 'Aguardando';
  vivo.style.color = est.conectado ? '#4ade80' : '';
  vivo.title = est.conectado ? 'Recebendo eventos do Claude Code' : 'Nenhum evento ainda: faça um pedido no Claude Code (numa sessão aberta depois da configuração)';
  let trabalhando = 0;
  for (const a of agentes) {
    const e = est.agentes[a.dados.slug];
    let status = e?.status || 'parado';
    if (status === 'concluido' && est.agora - e.desde > CONCLUIDO_POR) status = 'parado';
    if (status === 'trabalhando') trabalhando++;
    const mudou = status !== a.status || (e?.tarefa || '') !== a.tarefa;
    a.status = status;
    a.tarefa = e?.tarefa || '';
    if (!mudou) continue;
    a.rotulo.classList.remove('trabalhando', 'concluido');
    if (status !== 'parado') a.rotulo.classList.add(status);
    a.rotuloEm.textContent = `· ${ROTULO_STATUS[status]}`;
    a.bolha.textContent = status === 'trabalhando' ? a.perfil.icone : status === 'concluido' ? '✅' : '';
    a.bolha.title = a.tarefa || '';
    a.bolha.classList.toggle('oculto', status === 'parado');
    a.chip.className = `status ${status}`;
    a.chip.innerHTML = `<span class="pt ${COR_PONTO[status]}"></span>${ROTULO_STATUS[status][0].toUpperCase() + ROTULO_STATUS[status].slice(1)}`;
    if (selecionado === a && $('detStatus')) $('detStatus').outerHTML = chipHtml(a);
  }
  $('sTrab').textContent = `${trabalhando}/${agentes.length}`;
  $('sConcl').textContent = est.concluidasHoje ?? 0;
  $('resumoEquipe').textContent = `${agentes.length} agentes · ${trabalhando ? `${trabalhando} trabalhando` : 'ninguém trabalhando agora'}`;
  document.querySelector('.marca .pt').className = `pt ${trabalhando ? 'verde' : 'cinza'}`;

  const feed = $('feed');
  if (est.feed.length) {
    feed.innerHTML = est.feed.map((f) => `<li style="--cor:${corDe(f.agente)}">
        <b>${esc(nomeDe(f.agente))}</b>${f.para ? ` → <b>${esc(nomeDe(f.para))}</b>` : ''}: ${esc(f.texto)}
        <time>${hora(f.t)}</time></li>`).join('');
  }
}
async function buscarEstado() {
  try {
    const r = await fetch('/estado', { cache: 'no-store' });
    if (r.ok) aplicarEstado(await r.json());
  } catch { /* servidor parado: tenta de novo */ }
}
buscarEstado();
setInterval(buscarEstado, 2000);

// painel no celular
function abrirPainelCelular() { $('esq').classList.add('aberto'); }
function fecharPainelCelular() { $('esq').classList.remove('aberto'); }
$('btnPainel').onclick = () => $('esq').classList.toggle('aberto');

// ---------- Câmera: voo suave ----------
let voo = null;
function voar(pos, alvo, dur = 1.1) {
  voo = { p0: camera.position.clone(), a0: controles.target.clone(), p1: pos.clone(), a1: alvo.clone(), t: 0, dur };
}

// ---------- Modo "Entrar" (andar pelo escritório) ----------
let modo = 'geral';
const andar = { yaw: Math.PI, pitch: -0.05, pos: new THREE.Vector3(0, 1.6, 18) };
const teclas = new Set();
function trocarModo(novo, animar = true) {
  if (novo === modo) return;
  modo = novo;
  document.querySelectorAll('#modos button').forEach((b) => b.classList.toggle('on', b.dataset.modo === novo));
  const andando = novo === 'andar';
  controles.enabled = !andando;
  $('dica').classList.toggle('oculto', !andando);
  $('setas').classList.toggle('oculto', !andando);
  $('esq').classList.toggle('oculto', andando);
  if (andando) {
    voo = null;
    desselecionar();
    andar.pos.set(0, 1.6, 18); andar.yaw = Math.PI; andar.pitch = -0.05;
    marcarSala('');
    fecharPainelCelular();
  } else if (animar) {
    camera.position.set(andar.pos.x, 30, andar.pos.z + 30);
    controles.target.set(0, 0, 0);
    voar(VISTA_GERAL.pos, VISTA_GERAL.alvo);
    marcarSala('geral');
  }
}
document.querySelectorAll('#modos button').forEach((b) => (b.onclick = () => trocarModo(b.dataset.modo)));

const livre = (x, z) => !colisores.some((c) => x > c.x0 - 0.3 && x < c.x1 + 0.3 && z > c.z0 - 0.3 && z < c.z1 + 0.3);
addEventListener('keydown', (e) => {
  if (e.target.tagName === 'TEXTAREA') return;
  const k = { KeyW: 'frente', ArrowUp: 'frente', KeyS: 'tras', ArrowDown: 'tras', KeyA: 'esq', ArrowLeft: 'esq', KeyD: 'dir', ArrowRight: 'dir' }[e.code];
  if (k && modo === 'andar') { teclas.add(k); e.preventDefault(); }
  if (e.code === 'Escape') { if (modo === 'andar') trocarModo('geral'); else desselecionar(); }
});
addEventListener('keyup', (e) => {
  const k = { KeyW: 'frente', ArrowUp: 'frente', KeyS: 'tras', ArrowDown: 'tras', KeyA: 'esq', ArrowLeft: 'esq', KeyD: 'dir', ArrowRight: 'dir' }[e.code];
  if (k) teclas.delete(k);
});
addEventListener('blur', () => teclas.clear());
document.querySelectorAll('#setas button').forEach((b) => {
  const k = b.dataset.k;
  b.addEventListener('pointerdown', (e) => { e.preventDefault(); teclas.add(k); });
  for (const ev of ['pointerup', 'pointerleave', 'pointercancel']) b.addEventListener(ev, () => teclas.delete(k));
});

// arrastar para olhar + clique para selecionar
const canvas = renderer.domElement;
let toque = null;
canvas.addEventListener('pointerdown', (e) => { toque = { x: e.clientX, y: e.clientY, ux: e.clientX, uy: e.clientY, moveu: false }; });
canvas.addEventListener('pointermove', (e) => {
  if (!toque) return;
  if (Math.hypot(e.clientX - toque.x, e.clientY - toque.y) > 6) toque.moveu = true;
  if (modo === 'andar') {
    andar.yaw -= (e.clientX - toque.ux) * 0.005;
    andar.pitch = Math.max(-1.2, Math.min(1.2, andar.pitch - (e.clientY - toque.uy) * 0.004));
  }
  toque.ux = e.clientX; toque.uy = e.clientY;
});
const raio = new THREE.Raycaster();
canvas.addEventListener('pointerup', (e) => {
  const foiClique = toque && !toque.moveu;
  toque = null;
  if (!foiClique) return;
  const r = canvas.getBoundingClientRect();
  raio.setFromCamera(new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1), camera);
  const hit = raio.intersectObjects(clicaveis, false)[0];
  if (hit) selecionar(hit.object.userData.slug, modo === 'geral');
});
controles.addEventListener('start', () => { voo = null; });

// ---------- Loop ----------
const relogio = new THREE.Clock();
function quadro() {
  const dt = Math.min(relogio.getDelta(), 0.05);
  const t = relogio.elapsedTime;

  for (const a of agentes) {
    posar(a.p, a.status, t, a.fase, dt);
    if (a.anel.visible) a.anel.scale.setScalar(1 + Math.sin(t * 4) * 0.08);
    // andando, só aparecem os nomes de quem está perto
    a.rotObj.visible = modo !== 'andar' || a.anel.visible || a.grupo.position.distanceTo(camera.position) < 9;
  }

  if (modo === 'andar') {
    const f = new THREE.Vector3(Math.sin(andar.yaw), 0, Math.cos(andar.yaw));
    const dirV = new THREE.Vector3(-Math.cos(andar.yaw), 0, Math.sin(andar.yaw));
    const mov = new THREE.Vector3();
    if (teclas.has('frente')) mov.add(f);
    if (teclas.has('tras')) mov.sub(f);
    if (teclas.has('dir')) mov.add(dirV);
    if (teclas.has('esq')) mov.sub(dirV);
    if (mov.lengthSq()) {
      mov.normalize().multiplyScalar(4 * dt);
      const nx = Math.max(-40, Math.min(40, andar.pos.x + mov.x));
      const nz = Math.max(-35, Math.min(40, andar.pos.z + mov.z));
      if (livre(nx, andar.pos.z)) andar.pos.x = nx;
      if (livre(andar.pos.x, nz)) andar.pos.z = nz;
    }
    camera.position.copy(andar.pos);
    camera.lookAt(andar.pos.clone().add(new THREE.Vector3(
      Math.sin(andar.yaw) * Math.cos(andar.pitch), Math.sin(andar.pitch), Math.cos(andar.yaw) * Math.cos(andar.pitch))));
  } else {
    if (voo) {
      voo.t += dt;
      const k = Math.min(voo.t / voo.dur, 1);
      const e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      camera.position.lerpVectors(voo.p0, voo.p1, e);
      controles.target.lerpVectors(voo.a0, voo.a1, e);
      if (k >= 1) voo = null;
    }
    controles.update();
  }

  mundo.atualizar(camera, modo === 'andar', dt);
  tvCerebro.desenhar(performance.now() / 1000);

  // de longe, os rótulos viram só uma bolinha colorida (passe o mouse ou clique para ver o nome)
  document.body.classList.toggle('longe', modo === 'geral' && camera.position.distanceTo(controles.target) > 22);

  renderer.render(cena, camera);
  rotulos.render(cena, camera);
  requestAnimationFrame(quadro);
}
quadro();

// painéis começam logo abaixo da barra do topo (que pode quebrar em duas linhas)
const ajustarTopo = () => document.documentElement.style.setProperty('--topo', `${document.querySelector('.topo').getBoundingClientRect().bottom + 10}px`);
ajustarTopo();
addEventListener('resize', ajustarTopo);

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
  rotulos.setSize(innerWidth, innerHeight);
});
