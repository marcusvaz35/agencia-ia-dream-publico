// PERSONAGENS DAS FOLHAS (19/11/2026) — modo SPRITE (reserva simples até os modelos 3D ficarem prontos).
// Cada agente é um recorte da PRÓPRIA folha de personagem do CEO (PNG transparente feito por ferramentas/recortar-personagens.swift),
// em pé dentro da cena 3D, sempre virado para a câmera — nunca esticado nem achatado, mesmo vendo de cima.
// Sem deformar a imagem: só troca de imagem (com cross-fade de ~0,25 s) e sobe-desce.
//   'parado' / 'trabalhando' / 'ouvindo' (na mesa) → pose SENTADA na cadeira da própria sala (ao receber tarefa dá um pulinho)
//   'concluido' → levanta e COMEMORA alguns segundos na frente da cadeira, depois senta de novo
//   'em_pe' / 'conversando' / 'acenando' → EM PÉ, vista pelo ângulo da câmera: frente, 3/4, perfil, 3/4 costas, costas
//      (5 imagens + o outro lado espelhado = 8 direções)
//   'andando' → vista pela direção em que anda (frente / pose andando de lado / 3/4 costas / costas) + sobe-desce
// Dados: personagens/personagens.json (manifesto editável) + personagens/indice.json (gerado pelo script).
// Agente sem folha no JSON cai no boneco low-poly (bonecos.js), sem quebrar nada.
// API: carregarModelos() · criarPersonagem(slug, i, cor) · posar(p, pose, t, fase, dt) · definirCamera(camera)
//      · rostoDe(slug, expr) · expressoesDe(slug) · p.posicaoRotulo(vetor)
import * as THREE from 'three';
import * as LOWPOLY from './bonecos.js';

let MAN = { personagens: {}, estados: {} }, IX = {}, CAMERA = null, ANISO = 4;
const VERSAO = Date.now();
const texturas = new Map();
const TEMPO_COMEMORA = 6.5;   // segundos comemorando quando termina a tarefa
const TEMPO_FADE = 0.24;      // cross-fade entre imagens

export function definirCamera(c) { CAMERA = c; }
export function temFolha(slug) { return !!(IX[slug] && IX[slug].frente); }
export function rostoDe(slug, expr = 'retrato') {
  const s = IX[slug];
  if (!s) return null;
  const e = (expr === 'retrato' ? s.retrato : s['rosto_' + expr]) || s.rosto_neutro || s.retrato;
  return e ? `/personagens/${e.arquivo}?v=${VERSAO}` : null;
}
export function expressoesDe(slug) { return Object.keys(IX[slug] || {}).filter((k) => k.startsWith('rosto_')).map((k) => k.slice(6)); }
export const estados = () => MAN.estados || {};

export async function carregarModelos(opcoes = {}) {
  if (opcoes.anisotropia) ANISO = Math.min(8, opcoes.anisotropia);
  try {
    const [m, i] = await Promise.all([
      fetch('/personagens/personagens.json', { cache: 'no-store' }).then((r) => r.json()),
      fetch('/personagens/indice.json', { cache: 'no-store' }).then((r) => r.json()),
    ]);
    MAN = m; IX = i;
  } catch (e) { console.warn('Personagens das folhas indisponíveis (rode bash ferramentas/recortar-personagens.sh); usando low-poly.', e); }
  await LOWPOLY.carregarModelos();
  const E = MAN.estados || {};
  const usadas = new Set(['frente', 'tres_quartos', 'perfil', 'costas', 'tres_quartos_costas', E.trabalhando || 'sentado', E.andando || 'andando', E.terminou || 'comemorando']);
  const loader = new THREE.TextureLoader();
  const lista = [];
  for (const s of Object.values(IX)) for (const k of Object.keys(s)) if (usadas.has(k) && !texturas.has(s[k].arquivo)) { texturas.set(s[k].arquivo, null); lista.push(s[k].arquivo); }
  await Promise.all(lista.map(async (arq) => {
    try {
      const t = await loader.loadAsync(`/personagens/${arq}?v=${VERSAO}`);
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO; t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
      texturas.set(arq, t);
    } catch { texturas.delete(arq); }
  }));
}

// Billboard: o quadro fica de frente para a tela (sem achatar quando a câmera está alta), com a âncora (pé/assento) presa no
// chão/cadeira. Profundidade = a de um ponto no meio do corpo, puxado ~22 cm para a câmera: mesa, monitor e encosto que estão
// ATRÁS não cortam o personagem; parede ou móvel na FRENTE dele cobre normalmente.
function criarMaterial() {
  const u = { uTam: { value: new THREE.Vector2(1, 1) }, uAnc: { value: new THREE.Vector2(0.5, 0) }, uEsp: { value: 0 }, uProf: { value: new THREE.Vector2(0.9, 0.22) } };
  const mat = new THREE.MeshBasicMaterial({ transparent: true, alphaTest: 0.03, depthWrite: true, toneMapped: false, side: THREE.DoubleSide });
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = 'uniform vec2 uTam; uniform vec2 uAnc; uniform float uEsp; uniform vec2 uProf;\n' + sh.vertexShader
      .replace('#include <uv_vertex>', '#include <uv_vertex>\n#ifdef USE_MAP\n  vMapUv.x = mix(vMapUv.x, 1.0 - vMapUv.x, uEsp);\n#endif')
      .replace('#include <project_vertex>', `
  vec4 ancoraMV = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0);
  vec4 mvPosition = ancoraMV;
  mvPosition.xy += (uv - uAnc) * uTam;
  gl_Position = projectionMatrix * mvPosition;
  vec4 pProf = ancoraMV + viewMatrix * vec4(0.0, uProf.x, 0.0, 0.0);
  pProf.z += uProf.y;
  vec4 cProf = projectionMatrix * pProf;
  gl_Position.z = clamp(cProf.z / cProf.w, -1.0, 1.0) * gl_Position.w;`);
  };
  mat.customProgramCacheKey = () => 'sprite-folha-v3';
  mat.userData.u = u;
  return mat;
}

const GEO_QUAD = new THREE.PlaneGeometry(1, 1);
const MAT_SOMBRA = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const c = cv.getContext('2d'); const g = c.createRadialGradient(64, 64, 4, 64, 64, 62);
  g.addColorStop(0, 'rgba(0,0,0,0.62)'); g.addColorStop(0.55, 'rgba(0,0,0,0.3)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = g; c.fillRect(0, 0, 128, 128);
  return new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false, opacity: 0.85, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
})();

export function criarPersonagem(slug, i, cor) {
  const s = IX[slug];
  if (!s || !s.frente || !texturas.get(s.frente.arquivo)) { const p = LOWPOLY.criarPersonagem(slug, i, cor); p.lowpoly = true; return p; }
  const raiz = new THREE.Group();
  const corpo = new THREE.Group(); raiz.add(corpo);
  const malhas = [0, 1].map((k) => {
    const m = new THREE.Mesh(GEO_QUAD, criarMaterial());
    m.frustumCulled = false; m.renderOrder = 3; m.name = `sprite-${slug}-${k}`; m.visible = k === 0;
    m.userData.chave = null; corpo.add(m); return m;
  });
  const sombra = new THREE.Mesh(GEO_QUAD, MAT_SOMBRA);
  sombra.rotation.x = -Math.PI / 2; sombra.position.y = 0.014; sombra.renderOrder = 1; sombra.scale.set(0.8, 0.55, 1);
  raiz.add(sombra);
  const alvo = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 0.95, 4, 8), new THREE.MeshBasicMaterial());
  alvo.position.y = 0.85; alvo.visible = false; raiz.add(alvo); // área de clique (invisível)
  const p = { raiz, corpo, malhas, ativa: 0, fade: 1, sombra, partes: [alvo], ciclo: 0, slug, s, folha: true, alturaAssento: 0.49,
    st: { pose: null, anterior: null, desde: 0, vista: 0, vistaAnda: 1, esp: false, z: 0 } };
  p.posicaoRotulo = (v) => posicaoRotulo(p, v);
  aplicarImagem(p, p.malhas[0], 'frente', false);
  return p;
}

const tem = (p, k) => k && p.s[k] && texturas.get(p.s[k].arquivo);
function aplicarImagem(p, malha, chave, esp) {
  const e = p.s[chave], u = malha.material.userData.u;
  malha.material.map = texturas.get(e.arquivo);
  u.uTam.value.set(e.w * e.mPorPx, e.h * e.mPorPx);
  const ax = e.pe[0] / e.w;
  u.uAnc.value.set(esp ? 1 - ax : ax, 1 - e.pe[1] / e.h);
  u.uEsp.value = esp ? 1 : 0;
  malha.userData.chave = chave; malha.userData.esp = esp;
}
// troca de imagem com cross-fade: a antiga some (sem gravar profundidade) enquanto a nova aparece por cima
function trocar(p, chave, esp) {
  const atual = p.malhas[p.ativa];
  if (atual.userData.chave === chave && atual.userData.esp === esp) return atual;
  if (atual.userData.chave === null) { aplicarImagem(p, atual, chave, esp); return atual; }
  const nova = p.malhas[1 - p.ativa];
  aplicarImagem(p, nova, chave, esp);
  nova.position.copy(atual.position);
  nova.visible = true; nova.renderOrder = 3; nova.material.depthWrite = true; nova.material.opacity = 0;
  atual.renderOrder = 2; atual.material.depthWrite = false;
  p.ativa = 1 - p.ativa; p.fade = 0;
  return nova;
}

const VISTAS = ['frente', 'tres_quartos', 'perfil', 'tres_quartos_costas', 'costas'];
const _cam = new THREE.Vector3(), _pos = new THREE.Vector3();
// ângulo (rad, -π..π) entre para onde o personagem olha e a câmera. Negativo = câmera do lado DIREITO dele (imagem como na folha).
function anguloCamera(p) {
  const g = p.raiz.parent;
  if (!CAMERA || !g) return 0;
  g.getWorldPosition(_pos);
  _cam.copy(CAMERA.position).sub(_pos);
  const yaw = g.rotation.y, fx = Math.sin(yaw), fz = Math.cos(yaw);
  return Math.atan2(fz * _cam.x - fx * _cam.z, fx * _cam.x + fz * _cam.z);
}

export function posar(p, pose, t, fase, dt) {
  if (p.lowpoly) return LOWPOLY.posar(p, pose === 'ouvindo' ? 'parado' : pose === 'acenando' ? 'conversando' : pose, t, fase, dt);
  const st = p.st, E = MAN.estados || {};
  dt = Math.min(Math.max(dt || 0.016, 0.001), 0.1);
  if (pose !== st.pose) { st.anterior = st.pose; st.desde = t; st.pose = pose; }
  const desde = t - st.desde;
  const th = anguloCamera(p), abs = Math.abs(th);
  const v = abs / (Math.PI / 4);
  if (Math.abs(v - st.vista) > 0.62) st.vista = Math.round(v); // folga para não ficar trocando na divisa
  if (th > 0.12) st.esp = true; else if (th < -0.12) st.esp = false;
  const kSent = E.trabalhando || 'sentado', kAnda = E.andando || 'andando', kFest = E.terminou || 'comemorando';
  let chave, esp = false, ancY = 0, zAlvo = 0, bob = 0, lift = 0.9, sombra = 1;
  const naMesa = pose === 'parado' || pose === 'trabalhando' || pose === 'concluido' || pose === 'ouvindo';
  const festa = pose === 'concluido' && desde < TEMPO_COMEMORA && tem(p, kFest);
  if (naMesa && !festa && tem(p, kSent)) {
    chave = kSent; const e = p.s[kSent];
    ancY = Math.max(p.alturaAssento, (e.h - e.pe[1]) * e.mPorPx - 0.02); // pés não afundam no chão
    esp = e.espelhavel ? st.esp : false; lift = 0.3; sombra = 1.25;
    if (pose === 'trabalhando' && st.anterior !== 'trabalhando' && desde < 0.7) bob = 0.05 * Math.max(0, Math.sin(desde * 9)) * (1 - desde / 0.7); // pulinho ao receber a tarefa
    if (pose === 'ouvindo') bob = 0.012 * Math.abs(Math.sin(t * 3.4));
  } else if (festa) {
    chave = kFest; zAlvo = 0.5; esp = p.s[kFest].espelhavel ? st.esp : false;
    bob = Math.max(0, Math.sin(desde * 7.5)) * 0.07 * Math.max(0, 1 - desde / TEMPO_COMEMORA);
  } else if (pose === 'andando') {
    const va = abs < 0.44 ? 0 : abs < 2.0 ? 1 : abs < 2.8 ? 2 : 3; // frente · de lado · 3/4 costas · costas
    if (va !== st.vistaAnda && Math.abs(abs - [0.22, 1.2, 2.4, 3.0][st.vistaAnda]) > 0.55) st.vistaAnda = va;
    bob = Math.abs(Math.sin(p.ciclo * 0.6)) * 0.035;
    if (st.vistaAnda === 1 && tem(p, kAnda)) { chave = kAnda; esp = st.esp !== (p.s[kAnda].olha === 'esquerda'); }
    else {
      chave = ['frente', 'tres_quartos', 'tres_quartos_costas', 'costas'][st.vistaAnda];
      esp = st.vistaAnda === 0 || st.vistaAnda === 3 ? false : st.esp;
    }
    sombra = 0.95;
  } else {
    const idx = Math.min(4, st.vista);
    chave = VISTAS[idx];
    esp = idx > 0 && idx < 4 ? st.esp : false;
    zAlvo = naMesa ? 0.5 : 0;
    if (pose === 'acenando') bob = 0.025 * Math.max(0, Math.sin(desde * 8)) * Math.max(0, 1 - desde / 1.1);
    if (pose === 'conversando') bob = 0.008 * Math.abs(Math.sin(t * 4.2 + fase));
  }
  if (!tem(p, chave)) { chave = 'frente'; esp = false; }
  const malha = trocar(p, chave, esp);
  p.fade = Math.min(1, p.fade + dt / TEMPO_FADE);
  const outra = p.malhas[1 - p.ativa];
  malha.material.opacity = p.fade;
  outra.material.opacity = 1 - p.fade; outra.visible = p.fade < 1;
  st.z += (zAlvo - st.z) * Math.min(1, dt * 5);
  malha.position.set(0, ancY + bob, st.z);
  malha.material.userData.u.uProf.value.set(lift, 0.22);
  p.sombra.position.z = st.z; p.sombra.scale.set(0.8 * sombra, 0.55 * sombra, 1);
}

// etiqueta (nome, anel, balão) logo acima da cabeça NA TELA — o sprite cresce "para cima da tela", não para cima do mundo.
const _up = new THREE.Vector3(), _Y = new THREE.Vector3(0, 1, 0);
function posicaoRotulo(p, alvo) {
  const m = p.malhas[p.ativa], u = m.material.userData.u;
  if (!m.userData.chave || !CAMERA) { alvo.set(0, 1.9, 0); return alvo; }
  const g = p.raiz.parent;
  _up.setFromMatrixColumn(CAMERA.matrixWorld, 1).normalize().applyAxisAngle(_Y, -(g ? g.rotation.y : 0));
  alvo.copy(m.position).addScaledVector(_up, (1 - u.uAnc.value.y) * u.uTam.value.y + 0.04);
  return alvo;
}
