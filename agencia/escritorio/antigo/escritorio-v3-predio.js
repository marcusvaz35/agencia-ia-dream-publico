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

const GER = 'gerente-geral';
const listaDados = [...DADOS.agentes].sort((a, b) => {
  const ia = ORDEM.indexOf(a.slug), ib = ORDEM.indexOf(b.slug);
  return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib);
});
{ const gi = listaDados.findIndex((d) => d.slug === GER); if (gi > 0) listaDados.unshift(...listaDados.splice(gi, 1)); }
const equipe = listaDados.map((dados) => ({ dados, perfil: PERFIL[dados.slug] || { nome: dados.slug, cor: '#94a3b8', icone: '💡' } }));
const mundo = criarMundo(equipe.map((e) => ({ slug: e.dados.slug, nome: e.perfil.nome, cor: e.perfil.cor, icone: e.perfil.icone })));
const cena = mundo.cena;
const colisores = mundo.colisores;
const tvCerebro = iniciarTvCerebro(mundo.telaCerebro);

const camera = new THREE.PerspectiveCamera(38, innerWidth / innerHeight, 0.1, 400);
// prédio alto: afasta a câmera para caber todos os andares; no computador desloca para a área livre ao lado do painel
const TAN = Math.tan(THREE.MathUtils.degToRad(19));
const ASPECTO = innerWidth / innerHeight;
const DIST = Math.max((mundo.altura / 2 + 10) / TAN * 1.12, 16 / (TAN * ASPECTO));
const VISAO_L = 2 * DIST * TAN * ASPECTO;
const DX = innerWidth > 860 ? -(170 / innerWidth) * VISAO_L : 0;
const VISTA_GERAL = { pos: new THREE.Vector3(DX + 12, mundo.altura * 0.5 + 5, DIST), alvo: new THREE.Vector3(DX, mundo.altura * 0.5, 0) };
camera.position.copy(VISTA_GERAL.pos);

const controles = new OrbitControls(camera, renderer.domElement);
controles.target.copy(VISTA_GERAL.alvo);
controles.enableDamping = true;
controles.maxPolarAngle = Math.PI * 0.495;
controles.minDistance = 3;
controles.maxDistance = 230;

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

document.getElementById('resumoEquipe').textContent = 'carregando personagens…';
await carregarModelos();

equipe.forEach(({ dados, perfil }, i) => {
  const salaInfo = mundo.salas[dados.slug];
  const g = new THREE.Group(); // posição no chão; o corpo senta/levanta dentro do personagem
  g.position.set(salaInfo.assento.x, salaInfo.assento.y, salaInfo.assento.z);
  g.rotation.y = salaInfo.assento.rot;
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

  agentes.push({ dados, perfil, sala: dados.slug, salaInfo, grupo: g, p, anel, rotulo: el, rotuloEm, bolha, rotObj: rot, fase: i * 1.7, status: 'parado', tarefa: '',
    ia: { estado: 'sentado', rota: [], poi: null, espera: 0, voltando: false, segIni: null, paradoDesde: null, limite: 0, jaPassou: false } });
});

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

// andares
const nav = $('salas');
const botoesSala = {};
function irParaNivel(L) {
  if (modo === 'gerente') trocarModo('geral', false);
  L = Math.max(0, Math.min(mundo.TOPO, L));
  andarFoco = L;
  marcarSala(L === 0 ? 'terreo' : L === mundo.TOPO ? GER : '');
  const s = mundo.niveis[L], cx = s.gerente ? 0 : (s.x0 + s.x1) / 2, topo = L === mundo.TOPO;
  voar(new THREE.Vector3(cx + (topo ? 3 : 1.5), s.y + (topo ? 5.5 : 3.4), topo ? 27 : 19), new THREE.Vector3(cx, s.y + (topo ? 1.8 : 1.3), 0));
}
let andarFoco = null;
for (const [id, nome, acao] of [['geral', 'Tudo', () => { andarFoco = null; irParaSala('geral'); }], ['terreo', 'Térreo', () => irParaNivel(0)], [GER, 'Cobertura', () => irParaNivel(mundo.TOPO)],
  ['desce', '▼', () => irParaNivel(andarFoco == null ? mundo.TOPO : andarFoco - 1)], ['sobe', '▲', () => irParaNivel(andarFoco == null ? 0 : andarFoco + 1)]]) {
  const b = document.createElement('button');
  b.textContent = nome;
  b.title = id === 'desce' ? 'Andar de baixo' : id === 'sobe' ? 'Andar de cima' : nome;
  b.onclick = acao;
  nav.appendChild(b);
  botoesSala[id] = b;
}
botoesSala.geral.classList.add('on');
function marcarSala(id) { for (const [k, b] of Object.entries(botoesSala)) b.classList.toggle('on', k === id); }
function irParaSala(id) {
  if (modo === 'gerente') trocarModo('geral', false);
  marcarSala(id);
  if (id === 'geral') voar(VISTA_GERAL.pos, VISTA_GERAL.alvo);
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
    andarFoco = a.salaInfo.nivel;
    voar(new THREE.Vector3(p.x + 1.5, p.y + 2.6, p.z + 13), new THREE.Vector3(p.x, p.y + 1.2, p.z));
    marcarSala('');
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

// ---------- Movimento dos agentes ----------
// Regra do CEO: quem recebe trabalho senta na mesa e fica lá; só levanta depois de MUITO tempo sem fazer nada.
// (?rapido na URL encurta os tempos só para demonstração.)
const FATOR_TEMPO = new URLSearchParams(location.search).has('rapido') ? 0.04 : 1;
const OCIOSO_PRIMEIRO = [6 * 60 * FATOR_TEMPO, 14 * 60 * FATOR_TEMPO]; // segundos parado antes do primeiro passeio
const OCIOSO_ENTRE = [3 * 60 * FATOR_TEMPO, 7 * 60 * FATOR_TEMPO];     // depois de voltar do passeio
const rnd = (a, b) => a + Math.random() * (b - a);
const lerpAng = (a, b, k) => { const d = ((((b - a) + Math.PI) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI) - Math.PI; return a + d * Math.min(1, k); };
const dentroDe = (r, x, z) => x > r.x0 && x < r.x1 && z > r.z0 && z < r.z1;
const HN = mundo.nivelH;
const nivelDe = (a) => Math.max(0, Math.min(mundo.TOPO, Math.round(a.grupo.position.y / HN)));
const pt = (q, y) => ({ x: q.x, y: q.y ?? y, z: q.z });

// caminho: sai da sala pela porta, desce/sobe a escada e entra na sala de destino
function montarRota(a, dest, nivelDest) {
  const casa = a.salaInfo, p = a.grupo.position, Lc = nivelDe(a);
  const sala = mundo.niveis[Lc], salaD = mundo.niveis[nivelDest];
  const dentro = dentroDe(sala, p.x, p.z);
  const naMesa = Lc === casa.nivel && dentro && Math.hypot(p.x - casa.assento.x, p.z - casa.assento.z) < 1.3;
  const pts = [];
  if (Lc === nivelDest && dentro) {
    if (naMesa) pts.push(pt(casa.lado, sala.y));
    pts.push(pt(dest, salaD.y));
    return pts;
  }
  if (dentro) { if (naMesa) pts.push(pt(casa.lado, sala.y)); pts.push(pt(sala.porta.dentro, sala.y), pt(sala.porta.fora, sala.y)); }
  else pts.push(pt(sala.porta.fora, sala.y));
  pts.push(...mundo.rotaEntreNiveis(Lc, nivelDest));
  if (Lc !== nivelDest) pts.push(pt(salaD.porta.fora, salaD.y));
  pts.push(pt(salaD.porta.dentro, salaD.y));
  if (dest === casa.assento) pts.push(pt(casa.lado, salaD.y));
  pts.push(pt(dest, salaD.y));
  return pts;
}
function iniciarPasseio(a) {
  const L = nivelDe(a);
  const proprios = a.salaInfo.pois;
  const vizinhos = [];
  for (let k = Math.max(0, L - 3); k <= Math.min(mundo.TOPO, L + 3); k++) if (k !== L && k !== a.salaInfo.nivel) vizinhos.push(...mundo.niveis[k].pois);
  const recepcao = L <= 6 ? mundo.terreo.pois : [];
  const sorte = Math.random();
  let lista = sorte < 0.6 ? proprios : sorte < 0.85 ? vizinhos : recepcao;
  if (!lista.length) lista = proprios;
  lista = lista.filter((q) => !q.dono || q.dono === a);
  const poi = lista[(Math.random() * lista.length) | 0];
  if (!poi) return;
  poi.dono = a;
  a.ia.poi = poi; a.ia.voltando = false; a.ia.estado = 'indo'; a.ia.segIni = null;
  a.ia.rota = montarRota(a, poi, poi.nivel);
}
function voltarParaCasa(a) {
  if (a.ia.poi && a.ia.poi.dono === a) a.ia.poi.dono = null;
  a.ia.poi = null; a.ia.voltando = true; a.ia.estado = 'indo'; a.ia.segIni = null;
  a.ia.rota = montarRota(a, a.salaInfo.assento, a.salaInfo.nivel);
}
function atualizarAgente(a, dt, t) {
  const ia = a.ia, g = a.grupo, trabalhando = a.status === 'trabalhando';
  let pose = a.status;
  if (ia.estado === 'sentado') {
    g.rotation.y = lerpAng(g.rotation.y, a.salaInfo.assento.rot, dt * 6);
    if (a.status !== 'parado') ia.paradoDesde = null; // trabalhando ou acabou de concluir: relógio do ócio zera
    else {
      if (ia.paradoDesde == null) { ia.paradoDesde = t; ia.limite = rnd(...(ia.jaPassou ? OCIOSO_ENTRE : OCIOSO_PRIMEIRO)); }
      if (t - ia.paradoDesde > ia.limite) iniciarPasseio(a);
    }
  } else if (ia.estado === 'indo') {
    pose = 'andando';
    if (trabalhando && !ia.voltando) voltarParaCasa(a); // recebeu trabalho: volta e senta
    const alvo = ia.rota[0];
    if (!alvo) ia.estado = 'sentado';
    else {
      if (!ia.segIni) ia.segIni = { y: g.position.y, d: Math.max(0.001, Math.hypot(alvo.x - g.position.x, alvo.z - g.position.z)) };
      const dx = alvo.x - g.position.x, dz = alvo.z - g.position.z, d = Math.hypot(dx, dz);
      const naEscada = Math.abs(alvo.y - ia.segIni.y) > 0.05;
      const vel = (ia.voltando && trabalhando ? 2.0 : 1.4) * (naEscada ? 0.85 : 1);
      if (d < 0.08) {
        g.position.y = alvo.y; ia.rota.shift(); ia.segIni = null;
        if (!ia.rota.length) {
          if (ia.voltando) { ia.estado = 'sentado'; ia.jaPassou = true; ia.paradoDesde = null; const s = a.salaInfo.assento; g.position.set(s.x, s.y, s.z); }
          else { ia.estado = 'emPe'; ia.espera = t + rnd(8, 18); }
        }
      } else {
        const passo = Math.min(d, vel * dt);
        g.position.x += (dx / d) * passo; g.position.z += (dz / d) * passo;
        g.position.y = ia.segIni.y + (alvo.y - ia.segIni.y) * (1 - Math.max(0, d - passo) / ia.segIni.d);
        g.rotation.y = lerpAng(g.rotation.y, Math.atan2(dx, dz), dt * 9);
        a.p.vel = vel;
        a.p.ciclo += dt * vel * 6.2;
      }
    }
  } else if (ia.estado === 'emPe') {
    pose = ia.poi && ia.poi.sentar ? 'parado' : 'em_pe';
    if (ia.poi) g.rotation.y = lerpAng(g.rotation.y, ia.poi.rot, dt * 5);
    if (trabalhando || t > ia.espera) voltarParaCasa(a);
  }
  posar(a.p, pose, t, a.fase, dt);
}

// ---------- Modo "Assumir o Gerente" (3ª pessoa) ----------
let modo = 'geral';
const gerente = agentes.find((a) => a.dados.slug === GER);
let controlado = null;
const cam3 = { yaw: 0, pitch: 0.32, dist: 4.8, pos: new THREE.Vector3() };
const teclas = new Set();
const bate = (lista, x, z) => lista.some((c) => x > c.x0 - 0.28 && x < c.x1 + 0.28 && z > c.z0 - 0.28 && z < c.z1 + 0.28);
const L = mundo.limites;
function trocarModo(novo, animar = true) {
  if (novo === modo) return;
  if (novo === 'gerente' && !gerente) return toast('Não há gerente na equipe');
  const antes = modo;
  modo = novo;
  document.querySelectorAll('#modos button').forEach((b) => b.classList.toggle('on', b.dataset.modo === novo));
  const assumindo = novo === 'gerente';
  controles.enabled = !assumindo;
  $('dica').classList.toggle('oculto', !assumindo);
  $('setas').classList.toggle('oculto', !assumindo);
  $('esq').classList.toggle('oculto', assumindo);
  if (assumindo) {
    voo = null;
    desselecionar();
    marcarSala('');
    fecharPainelCelular();
    controlado = gerente;
    if (gerente.ia.poi && gerente.ia.poi.dono === gerente) gerente.ia.poi.dono = null;
    gerente.ia.estado = 'controlado'; gerente.ia.poi = null;
    cam3.yaw = gerente.grupo.rotation.y; cam3.pitch = 0.32; cam3.dist = 4.8;
    cam3.pos.copy(camera.position);
    $('dica').innerHTML = 'Você é o <b>Gerente-Geral</b> · <b>W A S D</b> andar (a escada leva aos andares) · <b>Shift</b> correr · arraste para girar a câmera · roda do mouse aproxima · <b>Esc</b> sair';
  } else {
    if (antes === 'gerente' && controlado) {
      const p = controlado.grupo.position;
      controles.target.set(p.x, p.y + 1, p.z);
      controlado = null;
      voltarParaCasa(gerente); // o gerente volta sozinho para a mesa
    }
    teclas.clear();
    if (animar) { voar(VISTA_GERAL.pos, VISTA_GERAL.alvo); marcarSala('geral'); }
  }
}
document.querySelectorAll('#modos button').forEach((b) => (b.onclick = () => trocarModo(b.dataset.modo)));

const MAPA_TECLAS = { KeyW: 'frente', ArrowUp: 'frente', KeyS: 'tras', ArrowDown: 'tras', KeyA: 'esq', ArrowLeft: 'esq', KeyD: 'dir', ArrowRight: 'dir' };
addEventListener('keydown', (e) => {
  if (e.target.tagName === 'TEXTAREA') return;
  const k = MAPA_TECLAS[e.code];
  if (k && modo === 'gerente') { teclas.add(k); e.preventDefault(); }
  if (e.code === 'ShiftLeft' || e.code === 'ShiftRight') teclas.add('correr');
  if (e.code === 'Escape') { if (modo === 'gerente') trocarModo('geral'); else desselecionar(); }
});
addEventListener('keyup', (e) => {
  const k = MAPA_TECLAS[e.code];
  if (k) teclas.delete(k);
  if (e.code === 'ShiftLeft' || e.code === 'ShiftRight') teclas.delete('correr');
});
addEventListener('blur', () => teclas.clear());
document.querySelectorAll('#setas button').forEach((b) => {
  const k = b.dataset.k;
  b.addEventListener('pointerdown', (e) => { e.preventDefault(); teclas.add(k); });
  for (const ev of ['pointerup', 'pointerleave', 'pointercancel']) b.addEventListener(ev, () => teclas.delete(k));
});

// arrastar para girar a câmera (3ª pessoa) + clique para selecionar
const canvas = renderer.domElement;
let toque = null;
canvas.addEventListener('pointerdown', (e) => { toque = { x: e.clientX, y: e.clientY, ux: e.clientX, uy: e.clientY, moveu: false }; });
canvas.addEventListener('pointermove', (e) => {
  if (!toque) return;
  if (Math.hypot(e.clientX - toque.x, e.clientY - toque.y) > 6) toque.moveu = true;
  if (modo === 'gerente') {
    cam3.yaw -= (e.clientX - toque.ux) * 0.006;
    cam3.pitch = Math.max(0.02, Math.min(1.2, cam3.pitch + (e.clientY - toque.uy) * 0.004));
  }
  toque.ux = e.clientX; toque.uy = e.clientY;
});
canvas.addEventListener('wheel', (e) => { if (modo === 'gerente') { cam3.dist = Math.max(2.2, Math.min(9, cam3.dist + e.deltaY * 0.004)); e.preventDefault(); } }, { passive: false });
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

function atualizarControlado(dt, t) {
  const a = controlado, g = a.grupo;
  const fx = Math.sin(cam3.yaw), fz = Math.cos(cam3.yaw);
  const rx = -fz, rz = fx;
  let mx = 0, mz = 0;
  if (teclas.has('frente')) { mx += fx; mz += fz; }
  if (teclas.has('tras')) { mx -= fx; mz -= fz; }
  if (teclas.has('dir')) { mx += rx; mz += rz; }
  if (teclas.has('esq')) { mx -= rx; mz -= rz; }
  const len = Math.hypot(mx, mz);
  let pose = 'em_pe';
  if (len > 0) {
    const vel = teclas.has('correr') ? 4.4 : 2.5;
    mx /= len; mz /= len;
    const nx = Math.max(L.x0 - 10, Math.min(L.x1 + 10, g.position.x + mx * vel * dt));
    const nz = Math.max(L.z0 - 8, Math.min(L.z1 + 12, g.position.z + mz * vel * dt));
    const col = mundo.colisoresDe(g.position.y);
    const ok = (x, z) => !bate(col, x, z) && mundo.alturaDoChao(x, z, g.position.y) !== null;
    if (ok(nx, g.position.z)) g.position.x = nx;
    if (ok(g.position.x, nz)) g.position.z = nz;
    g.rotation.y = lerpAng(g.rotation.y, Math.atan2(mx, mz), dt * 10);
    a.p.vel = vel;
    a.p.ciclo += dt * vel * 6.2;
    pose = 'andando';
  }
  const gy = mundo.alturaDoChao(g.position.x, g.position.z, g.position.y); // acompanha o chão: andares e rampa da escada
  if (gy !== null) g.position.y += (gy - g.position.y) * Math.min(1, dt * 12);
  posar(a.p, pose, t, a.fase, dt);
  // câmera atrás do personagem
  const alvo = new THREE.Vector3(g.position.x, g.position.y + 1.35, g.position.z);
  const cp = Math.cos(cam3.pitch);
  const desejada = new THREE.Vector3(alvo.x - fx * cam3.dist * cp, Math.max(g.position.y + 0.5, alvo.y + Math.sin(cam3.pitch) * cam3.dist), alvo.z - fz * cam3.dist * cp);
  cam3.pos.lerp(desejada, 1 - Math.exp(-dt * 12));
  camera.position.copy(cam3.pos);
  camera.lookAt(alvo);
}

// ---------- Loop ----------
const relogio = new THREE.Clock();
const ultimoSelPos = new THREE.Vector3();
let seguindo = null;
window.__escritorio = { agentes, mundo, camera }; // só para inspeção/depuração no console
function quadro() {
  const dt = Math.min(relogio.getDelta(), 0.05);
  const t = relogio.elapsedTime;

  for (const a of agentes) {
    if (a === controlado) continue;
    atualizarAgente(a, dt, t);
    if (a.anel.visible) a.anel.scale.setScalar(1 + Math.sin(t * 4) * 0.08);
  }
  if (controlado) {
    atualizarControlado(dt, t);
    if (controlado.anel.visible) controlado.anel.scale.setScalar(1 + Math.sin(t * 4) * 0.08);
    for (const a of agentes) a.rotObj.visible = a === controlado || a.anel.visible || a.grupo.position.distanceTo(controlado.grupo.position) < 9;
  } else {
    for (const a of agentes) a.rotObj.visible = true;
    if (voo) {
      voo.t += dt;
      const k = Math.min(voo.t / voo.dur, 1);
      const e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      camera.position.lerpVectors(voo.p0, voo.p1, e);
      controles.target.lerpVectors(voo.a0, voo.a1, e);
      if (k >= 1) voo = null;
    } else if (selecionado && modo === 'geral' && seguindo === selecionado) { // acompanha o agente selecionado quando ele passeia
      const p = selecionado.grupo.position;
      const d = p.clone().sub(ultimoSelPos);
      camera.position.add(d); controles.target.add(d);
    }
    controles.update();
  }
  seguindo = selecionado && modo === 'geral' && !voo ? selecionado : null;
  if (seguindo) ultimoSelPos.copy(seguindo.grupo.position);

  mundo.atualizar(camera, dt, t);
  tvCerebro.desenhar(performance.now() / 1000);

  // de longe, os rótulos viram só uma bolinha colorida (passe o mouse ou clique para ver o nome)
  document.body.classList.toggle('longe', modo === 'geral' && camera.position.distanceTo(controles.target) > 26);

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
