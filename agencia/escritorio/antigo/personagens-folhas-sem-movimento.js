// PERSONAGENS DAS FOLHAS (19/11/2026) — 2.5D fiel à arte do CEO, grátis e sem modelo 3D.
// Cada agente é um recorte da PRÓPRIA folha de personagem (PNG transparente feito por ferramentas/recortar-personagens.swift)
// em pé dentro da cena 3D, sempre virado para a câmera (nunca esticado nem achatado, mesmo vendo de cima), trocando de imagem:
//   trabalhando → pose SENTADA na cadeira da própria sala · parado → EM PÉ na frente da cadeira (frente / 3/4 / perfil / costas
//   conforme o ângulo entre a câmera e para onde ele olha; o outro lado é a mesma imagem espelhada) · andando → pose andando com
//   sobe-desce · terminou → pose COMEMORANDO por alguns segundos.
// Dados: escritorio/personagens/personagens.json (manifesto editável) + personagens/indice.json (gerado pelo script).
// Agente sem folha no JSON cai no boneco low-poly (bonecos.js), sem quebrar nada.
//
// API igual à dos outros motores: carregarModelos() · criarPersonagem(slug, i, cor) → { raiz, partes, ciclo, ... } · posar(p, pose, t, fase, dt)
// Extras: definirCamera(camera) · rostoDe(slug, expressao) → URL do PNG do rosto · p.posicaoRotulo(vetor) (etiqueta acima da cabeça).
import * as THREE from 'three';
import * as LOWPOLY from './bonecos.js';

let MAN = { personagens: {}, estados: {} }, IX = {}, CAMERA = null, ANISO = 4;
const VERSAO = Date.now();
const texturas = new Map();
const TEMPO_COMEMORA = 6.5; // segundos de comemoração quando termina a tarefa

export function definirCamera(c) { CAMERA = c; }
export function temFolha(slug) { return !!(IX[slug] && IX[slug].frente); }
// URL do rosto (retrato ou expressão): 'retrato' | 'neutro' | 'rindo' | 'pensando' | 'surpreso' | 'bravo' …
export function rostoDe(slug, expr = 'retrato') {
  const s = IX[slug];
  if (!s) return null;
  const e = (expr === 'retrato' ? s.retrato : s['rosto_' + expr]) || s.rosto_neutro || s.retrato;
  return e ? `/personagens/${e.arquivo}?v=${VERSAO}` : null;
}
export function expressoesDe(slug) {
  const s = IX[slug] || {};
  return Object.keys(s).filter((k) => k.startsWith('rosto_')).map((k) => k.slice(6));
}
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
  const usadas = ['frente', 'tres_quartos', 'perfil', 'costas', 'tres_quartos_costas', E.trabalhando || 'sentado', E.andando || 'andando', E.terminou || 'comemorando'];
  const loader = new THREE.TextureLoader();
  const lista = [];
  for (const s of Object.values(IX)) for (const k of usadas) if (s[k] && !texturas.has(s[k].arquivo)) { texturas.set(s[k].arquivo, null); lista.push(s[k].arquivo); }
  await Promise.all(lista.map(async (arq) => {
    try {
      const t = await loader.loadAsync(`/personagens/${arq}?v=${VERSAO}`);
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO; t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
      texturas.set(arq, t);
    } catch { texturas.delete(arq); }
  }));
}

// ---------- recursos compartilhados ----------
const GEO_QUAD = new THREE.PlaneGeometry(1, 1);
const GEO_SOMBRA = new THREE.PlaneGeometry(1, 1);
const MAT_SOMBRA = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const c = cv.getContext('2d'); const g = c.createRadialGradient(64, 64, 4, 64, 64, 62);
  g.addColorStop(0, 'rgba(0,0,0,0.62)'); g.addColorStop(0.55, 'rgba(0,0,0,0.32)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = g; c.fillRect(0, 0, 128, 128);
  const tx = new THREE.CanvasTexture(cv);
  return new THREE.MeshBasicMaterial({ map: tx, transparent: true, depthWrite: false, opacity: 0.85, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
})();

// Billboard: o quadro fica de frente para a tela (sem achatar quando a câmera está alta) com a âncora (pé/assento) presa no chão/cadeira.
// Profundidade: a de um ponto ~no meio do corpo, puxado um pouco para a câmera — assim mesa, monitor e encosto que estão
// ATRÁS não cortam o personagem, e o que está na frente dele (planta, parede baixa) cobre normalmente.
function materialSprite(u) {
  const mat = new THREE.MeshBasicMaterial({ transparent: true, alphaTest: 0.03, depthWrite: true, toneMapped: false, side: THREE.DoubleSide });
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, { uTam: u.tam, uAnc: u.anc, uEsp: u.esp, uProf: u.prof });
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
  mat.customProgramCacheKey = () => 'sprite-folha-v1';
  return mat;
}

export function criarPersonagem(slug, i, cor) {
  const s = IX[slug];
  if (!s || !s.frente || !texturas.get(s.frente.arquivo)) { const p = LOWPOLY.criarPersonagem(slug, i, cor); p.lowpoly = true; return p; }
  const raiz = new THREE.Group();
  const corpo = new THREE.Group(); raiz.add(corpo);
  const u = { tam: { value: new THREE.Vector2(1, 1) }, anc: { value: new THREE.Vector2(0.5, 0) }, esp: { value: 0 }, prof: { value: new THREE.Vector2(0.9, 0.3) } };
  const mat = materialSprite(u);
  mat.map = texturas.get(s.frente.arquivo);
  const malha = new THREE.Mesh(GEO_QUAD, mat);
  malha.frustumCulled = false; malha.renderOrder = 3; malha.name = 'sprite-' + slug;
  corpo.add(malha);
  const sombra = new THREE.Mesh(GEO_SOMBRA, MAT_SOMBRA);
  sombra.rotation.x = -Math.PI / 2; sombra.position.y = 0.014; sombra.renderOrder = 1; sombra.scale.set(0.8, 0.55, 1);
  raiz.add(sombra);
  const alvo = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 0.95, 4, 8), new THREE.MeshBasicMaterial());
  alvo.position.y = 0.85; alvo.visible = false; raiz.add(alvo);
  const p = { raiz, corpo, malha, mat, u, sombra, partes: [alvo], ciclo: 0, slug, s, folha: true, alturaAssento: 0.49,
    st: { pose: null, desde: 0, vista: 0, esp: false, chave: null, familia: null, pop: 1, z: 0, y: 0 } };
  p.posicaoRotulo = (alvoVec) => posicaoRotulo(p, alvoVec);
  usar(p, 'frente', false, 0, 0);
  return p;
}

const tem = (p, k) => k && p.s[k] && texturas.get(p.s[k].arquivo);
function usar(p, chave, esp, olhaEsq) {
  const e = p.s[chave];
  const tex = texturas.get(e.arquivo);
  if (p.mat.map !== tex) p.mat.map = tex;
  const espelhar = (esp !== !!olhaEsq); // imagem virada para a esquerda: inverte
  p.u.esp.value = espelhar ? 1 : 0;
  p.u.tam.value.set(e.w * e.mPorPx, e.h * e.mPorPx * p.st.pop);
  const ax = e.pe[0] / e.w;
  p.u.anc.value.set(espelhar ? 1 - ax : ax, 1 - e.pe[1] / e.h);
  p.st.chave = chave;
  return e;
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
  if (p.lowpoly) return LOWPOLY.posar(p, pose, t, fase, dt);
  const st = p.st, E = MAN.estados || {};
  dt = Math.min(Math.max(dt || 0.016, 0.001), 0.1);
  if (pose !== st.pose) { st.desde = t; st.pose = pose; }
  const th = anguloCamera(p), abs = Math.abs(th);
  // vista pela câmera, com folga para não ficar trocando na divisa
  const v = abs / (Math.PI / 4);
  if (Math.abs(v - st.vista) > 0.62) st.vista = Math.round(v);
  if (th > 0.1) st.esp = true; else if (th < -0.1) st.esp = false;
  let chave, esp = false, olhaEsq = false, familia, ancoraY = 0, zAlvo = 0, bob = 0, lift = 0.9, sombra = 1;
  const kSent = E.trabalhando || 'sentado', kAnda = E.andando || 'andando', kFest = E.terminou || 'comemorando';
  if (pose === 'trabalhando' && tem(p, kSent)) {
    chave = kSent; familia = 'sentado';
    const e = p.s[kSent];
    ancoraY = Math.max(p.alturaAssento, (e.h - e.pe[1]) * e.mPorPx - 0.02); // pés não afundam no chão
    esp = e.espelhavel ? st.esp : false; lift = 0.3; sombra = 1.25;
  } else if (pose === 'concluido' && t - st.desde < TEMPO_COMEMORA && tem(p, kFest)) {
    chave = kFest; familia = 'festa'; zAlvo = 0.5;
    const k = t - st.desde; bob = Math.max(0, Math.sin(k * 7.5)) * 0.07 * Math.max(0, 1 - k / TEMPO_COMEMORA);
    esp = p.s[kFest].espelhavel ? st.esp : false;
  } else if (pose === 'andando' && tem(p, kAnda) && abs < 2.2) {
    chave = kAnda; familia = 'anda'; esp = st.esp; olhaEsq = p.s[kAnda].olha === 'esquerda';
    bob = Math.abs(Math.sin(p.ciclo * 0.5)) * 0.035;
  } else {
    const idx = Math.min(4, st.vista);
    chave = VISTAS[idx]; familia = 'pe';
    if (!tem(p, chave)) chave = 'frente';
    esp = idx > 0 && idx < 4 ? st.esp : false;
    if (pose === 'andando') bob = Math.abs(Math.sin(p.ciclo * 0.5)) * 0.04;
    zAlvo = pose === 'parado' || pose === 'concluido' ? 0.5 : 0; // na mesa: em pé na frente da cadeira
  }
  // "pulinho" curto quando troca de sentado/em pé/andando/festa (disfarça a troca de imagem)
  if (familia !== st.familia) { if (st.familia) st.pop = 0.93; st.familia = familia; }
  st.pop += (1 - st.pop) * Math.min(1, dt * 9);
  st.z += (zAlvo - st.z) * Math.min(1, dt * 5);
  usar(p, chave, esp, olhaEsq);
  p.corpo.position.set(0, ancoraY + bob, st.z);
  p.u.prof.value.set(lift, 0.3);
  p.sombra.position.z = st.z; p.sombra.scale.set(0.8 * sombra, 0.55 * sombra, 1);
  p.sombra.material.opacity = 0.85;
}

// etiqueta (nome, anel, balão) logo acima da cabeça NA TELA — o sprite cresce "para cima da tela", não para cima do mundo.
const _up = new THREE.Vector3(), _Y = new THREE.Vector3(0, 1, 0);
function posicaoRotulo(p, alvo) {
  const e = p.s[p.st.chave];
  if (!e || !CAMERA) { alvo.set(0, 1.9, 0); return alvo; }
  const g = p.raiz.parent;
  _up.setFromMatrixColumn(CAMERA.matrixWorld, 1).normalize().applyAxisAngle(_Y, -(g ? g.rotation.y : 0));
  const topo = (1 - p.u.anc.value.y) * p.u.tam.value.y + 0.1;
  alvo.copy(p.corpo.position).addScaledVector(_up, topo);
  return alvo;
}
