// PERSONAGENS DAS FOLHAS (19/11/2026) — 2.5D fiel à arte do CEO, grátis, local e sem modelo 3D.
// Cada agente é um recorte da PRÓPRIA folha de personagem (PNG transparente feito por ferramentas/recortar-personagens.swift),
// em pé dentro da cena 3D, sempre virado para a câmera (nunca esticado nem achatado, mesmo vendo de cima).
//
// MOVIMENTO (estilo "recorte 2D"/Live2D, tudo por código): o recorte vira uma malha subdividida deformada por um ESQUELETO 2D
// (corpo, tronco, cabeça, 2 mãos, 2 pés) com pesos suaves, no shader — sem rasgar a imagem. A CABEÇA é sempre rígida
// (só gira/anda inteira: o rosto nunca estica). Os pontos do esqueleto são achados sozinhos pela silhueta e podem ser
// corrigidos à mão no personagens.json ("esqueleto": { cabeca:[x0,y0,x1,y1], pescoco:[x,y], cintura:[x,y], maos:[[x,y],[x,y]], pes:[[x,y],[x,y]] },
// em pixels da folha). Troca de imagem (sentar/levantar, virar) com cross-fade de ~0,25 s.
//
// Poses que o escritório pede: 'parado' (na mesa: SENTADO, respirando e olhando em volta) · 'trabalhando' (sentado digitando; ao
// receber a tarefa dá um "susto") · 'concluido' (levanta e COMEMORA alguns segundos, depois senta) · 'em_pe' (em pé, vista pelo
// ângulo da câmera: frente/3-4/perfil/3-4 costas/costas + espelho = 8 direções) · 'andando' (vista pela direção em que anda,
// pernas e braços alternados + sobe-desce) · 'conversando' (gesticula e acena com a cabeça) · 'acenando' (mão levantada).
// Agente sem folha no JSON cai no boneco low-poly (bonecos.js), sem quebrar nada.
// API: carregarModelos() · criarPersonagem(slug, i, cor) · posar(p, pose, t, fase, dt) · definirCamera(camera) · rostoDe(slug, expr)
//      · expressoesDe(slug) · esqueletoDe(slug, chave) · p.posicaoRotulo(vetor)
import * as THREE from 'three';
import * as LOWPOLY from './bonecos.js';

let MAN = { personagens: {}, estados: {} }, IX = {}, CAMERA = null, ANISO = 4;
const VERSAO = Date.now();
const texturas = new Map();
const TEMPO_COMEMORA = 6.5;   // segundos comemorando quando termina a tarefa
const TEMPO_FADE = 0.24;      // cross-fade entre imagens
const N_OSSOS = 7;            // corpo, tronco, cabeça, mão E, mão D, pé E, pé D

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
export const indice = () => IX;
export const manifesto = () => MAN;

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
  const usadas = new Set(['frente', 'tres_quartos', 'perfil', 'costas', 'tres_quartos_costas', E.trabalhando || 'sentado', E.andando || 'andando', E.terminou || 'comemorando', ...(opcoes.extras || [])]);
  const loader = new THREE.TextureLoader();
  const lista = [];
  for (const s of Object.values(IX)) for (const k of Object.keys(s)) if ((usadas.has(k) || opcoes.todas) && s[k].tipo !== 'rosto' && !texturas.has(s[k].arquivo)) { texturas.set(s[k].arquivo, null); lista.push(s[k].arquivo); }
  await Promise.all(lista.map(async (arq) => {
    try {
      const t = await loader.loadAsync(`/personagens/${arq}?v=${VERSAO}`);
      t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO; t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter;
      texturas.set(arq, t);
    } catch { texturas.delete(arq); }
  }));
}

// ======================================================================= esqueleto 2D
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const alfas = new Map();
function alfaDe(arq) {
  if (alfas.has(arq)) return alfas.get(arq);
  const img = texturas.get(arq)?.image;
  if (!img) return null;
  const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
  const c = cv.getContext('2d', { willReadFrequently: true }); c.drawImage(img, 0, 0);
  const d = c.getImageData(0, 0, cv.width, cv.height).data;
  const a = new Uint8Array(cv.width * cv.height);
  for (let i = 0; i < a.length; i++) a[i] = d[i * 4 + 3];
  const r = { a, w: cv.width, h: cv.height };
  alfas.set(arq, r);
  return r;
}
const cacheEsq = new Map();
// pontos do esqueleto (pixels do PNG, y para baixo): automáticos pela silhueta + correções do JSON
export function esqueletoDe(slug, chave) {
  const ck = slug + '/' + chave;
  if (cacheEsq.has(ck)) return cacheEsq.get(ck);
  const e = IX[slug]?.[chave];
  const al = e && alfaDe(e.arquivo);
  if (!al) return null;
  const item = MAN.personagens?.[slug]?.vistas?.[chave] || MAN.personagens?.[slug]?.poses?.[chave] || {};
  const sentado = !!item.assento;
  const { a, w, h } = al, P = (metros) => metros / e.mPorPx;
  const op = (x, y) => a[y * w + x] > 127;
  const corridas = (y) => { const r = []; let x0 = -1; for (let x = 0; x < w; x++) { const o = op(x, y); if (o && x0 < 0) x0 = x; if (!o && x0 >= 0) { if (x - x0 > 2) r.push([x0, x - 1]); x0 = -1; } } if (x0 >= 0 && w - x0 > 2) r.push([x0, w - 1]); return r; };
  const perto = (y, cx) => { let m = null, bd = 1e9; for (const q of corridas(y)) { const d = cx < q[0] ? q[0] - cx : cx > q[1] ? cx - q[1] : 0; if (d < bd) { bd = d; m = q; } } return m; };
  let T = 0; while (T < h - 1 && !corridas(T).length) T++;
  let B = h - 1; while (B > 0 && !corridas(B).length) B--;
  // cabeça: 1ª linha com uma corrida larga (≥ 13 cm) — punhos erguidos e dedos são mais estreitos
  let yC = T, cx = w / 2;
  for (let y = T; y < B; y++) { const q = corridas(y).find((r) => r[1] - r[0] >= P(0.13)); if (q) { yC = y; cx = (q[0] + q[1]) / 2; break; } }
  let topo = yC; while (topo > 0 && perto(topo - 1, cx) && (() => { const q = perto(topo - 1, cx); return cx >= q[0] - 2 && cx <= q[1] + 2; })()) topo--;
  // pescoço: corrida mais estreita entre 17 e 42 cm abaixo do topo da cabeça
  let yP = Math.round(topo + P(0.28)), minL = 1e9;
  for (let y = Math.round(topo + P(0.17)); y < Math.min(B, topo + P(0.42)); y++) { const q = perto(y, cx); if (q && q[1] - q[0] < minL) { minL = q[1] - q[0]; yP = y; } }
  let hx0 = 1e9, hx1 = -1;
  for (let y = topo; y <= yP; y++) { const q = perto(y, cx); if (q) { hx0 = Math.min(hx0, q[0]); hx1 = Math.max(hx1, q[1]); } }
  const qp = perto(yP, cx); const nx = qp ? (qp[0] + qp[1]) / 2 : cx;
  let esq = { cabeca: [hx0 - 2, topo - 2, hx1 + 2, yP], pescoco: [nx, yP], cintura: [nx, sentado ? e.pe[1] - P(0.08) : yP + P(0.40)], maos: [null, null], pes: [null, null], sentado };
  esq.quadril = sentado ? B : yP + P(0.52);
  // mãos: em pé, as corridas das pontas na altura das mãos; comemorando, o ponto mais alto de cada lado (punhos)
  const yM = Math.round(yP + P(0.58));
  if (!sentado && yM < B) { const r = corridas(yM); if (r.length >= 3 && r[0][1] - r[0][0] < P(0.2) && r[r.length - 1][1] - r[r.length - 1][0] < P(0.2)) esq.maos = [[(r[0][0] + r[0][1]) / 2, yM], [(r[r.length - 1][0] + r[r.length - 1][1]) / 2, yM]]; }
  if (topo - T > P(0.08)) { // algo acima da cabeça: punhos/mãos erguidos
    for (const lado of [0, 1]) { for (let y = T; y < topo; y++) { const r = corridas(y).filter((q) => (lado === 0 ? q[1] < hx0 + P(0.02) : q[0] > hx1 - P(0.02))); if (r.length) { const q = lado === 0 ? r[0] : r[r.length - 1]; esq.maos[lado] = [(q[0] + q[1]) / 2, y + P(0.05)]; break; } } }
  }
  // pés: as duas corridas mais afastadas perto do chão
  if (!sentado) { const yF = Math.round(B - P(0.05)); const r = corridas(yF); if (r.length >= 2) esq.pes = [[(r[0][0] + r[0][1]) / 2, yF], [(r[r.length - 1][0] + r[r.length - 1][1]) / 2, yF]]; else if (r.length === 1 && r[0][1] - r[0][0] > P(0.22)) esq.pes = [[r[0][0] + (r[0][1] - r[0][0]) * 0.25, yF], [r[0][0] + (r[0][1] - r[0][0]) * 0.75, yF]]; }
  // correções à mão (pixels da FOLHA → pixels do PNG)
  const man = item.esqueleto;
  if (man) {
    const [ox, oy] = e.origem, cv = (q) => (q ? [q[0] - ox, q[1] - oy] : null);
    if (man.cabeca) esq.cabeca = [man.cabeca[0] - ox, man.cabeca[1] - oy, man.cabeca[2] - ox, man.cabeca[3] - oy];
    if (man.pescoco) esq.pescoco = cv(man.pescoco);
    if (man.cintura) esq.cintura = cv(man.cintura);
    if (man.maos) esq.maos = man.maos.map(cv);
    if (man.pes) esq.pes = man.pes.map(cv);
    if (man.quadril) esq.quadril = man.quadril - oy;
  }
  cacheEsq.set(ck, esq);
  return esq;
}

// malha subdividida + pesos (corpo, tronco, cabeça, mãos, pés) por imagem
const GRADE = [22, 44];
const cacheGeo = new Map();
function geometriaDe(slug, chave) {
  const e = IX[slug][chave], ck = e.arquivo;
  if (cacheGeo.has(ck)) return cacheGeo.get(ck);
  const geo = new THREE.PlaneGeometry(1, 1, GRADE[0], GRADE[1]);
  const esq = esqueletoDe(slug, chave);
  const uv = geo.attributes.uv, n = uv.count;
  const pa = new Float32Array(n * 4), pb = new Float32Array(n * 4);
  const P = (m) => m / e.mPorPx, faixa = P(0.03);
  for (let i = 0; i < n; i++) {
    const X = uv.getX(i) * e.w, Y = (1 - uv.getY(i)) * e.h;
    let wc = 0, wm = [0, 0], wp = [0, 0], wt = 0;
    if (esq) {
      const [x0, y0, x1, y1] = esq.cabeca;
      const dx = Math.max(x0 - X, 0, X - x1), dy = Math.max(y0 - Y, 0, Y - y1);
      wc = 1 - ss(0, faixa, Math.hypot(dx, dy));
      esq.maos.forEach((q, k) => { if (q) wm[k] = 1 - ss(P(0.04), P(0.15), Math.hypot(X - q[0], Y - q[1])); });
      esq.pes.forEach((q, k) => { if (q) wp[k] = (1 - ss(P(0.06), P(0.22), Math.hypot(X - q[0], Y - q[1]))) * ss(esq.quadril - faixa, esq.quadril + faixa, Y); });
      wt = 1 - ss(esq.cintura[1] - faixa, esq.cintura[1] + faixa, Y);
    }
    // partição (soma 1): cabeça > mãos > pés > tronco > corpo
    let R = 1; const c = wc * R; R -= c;
    const m0 = wm[0] * R; R -= m0; const m1 = wm[1] * R; R -= m1;
    const p0 = wp[0] * R; R -= p0; const p1 = wp[1] * R; R -= p1;
    const t = wt * R; R -= t;
    pa.set([R, t, c, m0], i * 4); pb.set([m1, p0, p1, 0], i * 4);
  }
  geo.setAttribute('pesoA', new THREE.BufferAttribute(pa, 4));
  geo.setAttribute('pesoB', new THREE.BufferAttribute(pb, 4));
  cacheGeo.set(ck, geo);
  return geo;
}

// ======================================================================= material (billboard + deformação)
// O quadro fica de frente para a tela, com a âncora (pé/assento) presa no chão/cadeira. Profundidade = a de um ponto no meio
// do corpo, puxado ~22 cm para a câmera: mesa, monitor e encosto ATRÁS não cortam o personagem; parede/móvel na FRENTE cobre.
function criarMaterial() {
  const u = {
    uTam: { value: new THREE.Vector2(1, 1) }, uAnc: { value: new THREE.Vector2(0.5, 0) }, uEsp: { value: 0 }, uProf: { value: new THREE.Vector2(0.9, 0.22) },
    uMx: { value: Array.from({ length: N_OSSOS }, () => new THREE.Vector3(1, 0, 0)) }, uMy: { value: Array.from({ length: N_OSSOS }, () => new THREE.Vector3(0, 1, 0)) },
  };
  const mat = new THREE.MeshBasicMaterial({ transparent: true, alphaTest: 0.03, depthWrite: true, toneMapped: false, side: THREE.DoubleSide });
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = `uniform vec2 uTam; uniform vec2 uAnc; uniform float uEsp; uniform vec2 uProf;
uniform vec3 uMx[${N_OSSOS}]; uniform vec3 uMy[${N_OSSOS}];
attribute vec4 pesoA; attribute vec4 pesoB;
vec2 osso(int i, vec3 q) { return vec2(dot(uMx[i], q), dot(uMy[i], q)); }
` + sh.vertexShader.replace('#include <project_vertex>', `
  vec4 ancoraMV = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0);
  vec3 q = vec3((uv - uAnc) * uTam, 1.0);
  vec2 d = pesoA.x * osso(0, q) + pesoA.y * osso(1, q) + pesoA.z * osso(2, q) + pesoA.w * osso(3, q)
         + pesoB.x * osso(4, q) + pesoB.y * osso(5, q) + pesoB.z * osso(6, q);
  d.x *= 1.0 - 2.0 * uEsp;
  vec4 mvPosition = ancoraMV; mvPosition.xy += d;
  gl_Position = projectionMatrix * mvPosition;
  vec4 pProf = ancoraMV + viewMatrix * vec4(0.0, uProf.x, 0.0, 0.0);
  pProf.z += uProf.y;
  vec4 cProf = projectionMatrix * pProf;
  gl_Position.z = clamp(cProf.z / cProf.w, -1.0, 1.0) * gl_Position.w;`);
  };
  mat.customProgramCacheKey = () => 'sprite-folha-v2';
  mat.userData.u = u;
  return mat;
}

// ======================================================================= personagem
const GEO_SOMBRA = new THREE.PlaneGeometry(1, 1);
const MAT_SOMBRA = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const c = cv.getContext('2d'); const g = c.createRadialGradient(64, 64, 4, 64, 64, 62);
  g.addColorStop(0, 'rgba(0,0,0,0.62)'); g.addColorStop(0.55, 'rgba(0,0,0,0.3)'); g.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = g; c.fillRect(0, 0, 128, 128);
  return new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false, opacity: 0.85, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
})();
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
const rn = (x, seed = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return (hash(i + seed * 17.3) * 2 - 1) * (1 - u) + (hash(i + 1 + seed * 17.3) * 2 - 1) * u; };

export function criarPersonagem(slug, i, cor) {
  const s = IX[slug];
  if (!s || !s.frente || !texturas.get(s.frente.arquivo)) { const p = LOWPOLY.criarPersonagem(slug, i, cor); p.lowpoly = true; return p; }
  const raiz = new THREE.Group();
  const corpo = new THREE.Group(); raiz.add(corpo);
  const malhas = [0, 1].map((k) => {
    const m = new THREE.Mesh(geometriaDe(slug, 'frente'), criarMaterial());
    m.frustumCulled = false; m.renderOrder = 3; m.name = `sprite-${slug}-${k}`; m.visible = k === 0;
    m.userData.chave = null; corpo.add(m); return m;
  });
  const sombra = new THREE.Mesh(GEO_SOMBRA, MAT_SOMBRA);
  sombra.rotation.x = -Math.PI / 2; sombra.position.y = 0.014; sombra.renderOrder = 1; sombra.scale.set(0.8, 0.55, 1);
  raiz.add(sombra);
  const alvo = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 0.95, 4, 8), new THREE.MeshBasicMaterial());
  alvo.position.y = 0.85; alvo.visible = false; raiz.add(alvo);
  const k = 0.85 + 0.3 * hash(i * 7.3 + 1);
  const p = { raiz, corpo, malhas, ativa: 0, fade: 1, sombra, partes: [alvo], ciclo: 0, slug, s, folha: true, alturaAssento: 0.49, ritmo: k, semente: i * 3.7 + 0.5,
    st: { pose: null, anterior: null, desde: 0, vista: 0, vistaAnda: 1, esp: false, z: 0 } };
  p.posicaoRotulo = (v) => posicaoRotulo(p, v);
  aplicarImagem(p, p.malhas[0], 'frente', false);
  return p;
}

const tem = (p, k) => k && p.s[k] && texturas.get(p.s[k].arquivo);
function aplicarImagem(p, malha, chave, esp) {
  const e = p.s[chave], u = malha.material.userData.u;
  malha.material.map = texturas.get(e.arquivo);
  malha.geometry = geometriaDe(p.slug, chave);
  u.uTam.value.set(e.w * e.mPorPx, e.h * e.mPorPx);
  u.uAnc.value.set(e.pe[0] / e.w, 1 - e.pe[1] / e.h);
  u.uEsp.value = esp ? 1 : 0;
  malha.userData.chave = chave; malha.userData.esp = esp;
}
// troca de imagem com cross-fade: a malha antiga some (sem gravar profundidade), a nova aparece por cima
function trocar(p, chave, esp) {
  const atual = p.malhas[p.ativa];
  if (atual.userData.chave === chave && atual.userData.esp === esp) return atual;
  const nova = p.malhas[1 - p.ativa];
  aplicarImagem(p, nova, chave, esp);
  nova.position.copy(atual.position);
  nova.visible = true; nova.renderOrder = 3; nova.material.depthWrite = true; nova.material.opacity = 0;
  atual.renderOrder = 2; atual.material.depthWrite = false;
  p.ativa = 1 - p.ativa; p.fade = 0;
  return nova;
}

// ---------- matrizes 2D (a, b, c, d, tx, ty): x' = a x + b y + tx · y' = c x + d y + ty ----------
const I = () => [1, 0, 0, 1, 0, 0];
const mul = (M, N) => [M[0] * N[0] + M[1] * N[2], M[0] * N[1] + M[1] * N[3], M[2] * N[0] + M[3] * N[2], M[2] * N[1] + M[3] * N[3], M[0] * N[4] + M[1] * N[5] + M[4], M[2] * N[4] + M[3] * N[5] + M[5]];
const rot = (t, px, py) => { const c = Math.cos(t), s = Math.sin(t); return [c, -s, s, c, px - (c * px - s * py), py - (s * px + c * py)]; };
const esc = (sx, sy, px, py) => [sx, 0, 0, sy, px - sx * px, py - sy * py];
const tra = (x, y) => [1, 0, 0, 1, x, y];
const ap = (M, x, y) => [M[0] * x + M[1] * y + M[4], M[2] * x + M[3] * y + M[5]];

// aplica a "pose do esqueleto" (parâmetros em metros/radianos) nos uniforms da malha
function aplicarOssos(p, malha, A) {
  const e = p.s[malha.userData.chave], esq = esqueletoDe(p.slug, malha.userData.chave), u = malha.material.userData.u;
  if (!esq) return;
  const m = e.mPorPx, M = (q) => [(q[0] - e.pe[0]) * m, (e.pe[1] - q[1]) * m];
  const [wx, wy] = M(esq.cintura), [nx, ny] = M(esq.pescoco);
  const Mc = rot(A.corpo || 0, 0, 0);
  const Mt = mul(Mc, mul(rot(A.tronco || 0, wx, wy), esc(A.sx || 1, A.sy || 1, wx, wy)));
  const n2 = ap(Mt, nx, ny);
  const Mh = mul(tra(n2[0] - nx + (A.cabX || 0), n2[1] - ny + (A.cabY || 0)), rot((A.corpo || 0) + (A.tronco || 0) + (A.cab || 0), nx, ny));
  const ossos = [Mc, Mt, Mh];
  for (let k = 0; k < 2; k++) {
    const q = esq.maos[k];
    if (!q) { ossos.push(I()); continue; }
    const [hx, hy] = M(q), h2 = ap(Mt, hx, hy), d = A.maos?.[k] || [0, 0];
    ossos.push(tra(h2[0] - hx + d[0], h2[1] - hy + d[1]));
  }
  for (let k = 0; k < 2; k++) { const d = A.pes?.[k] || [0, 0]; ossos.push(tra(d[0], d[1])); }
  for (let i = 0; i < N_OSSOS; i++) { const O = ossos[i]; u.uMx.value[i].set(O[0], O[1], O[4]); u.uMy.value[i].set(O[2], O[3], O[5]); }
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
  if (pose !== st.pose) { st.anterior = st.pose; st.desde = t; st.pose = pose; }
  const desde = t - st.desde, k = p.ritmo, sd = p.semente;
  const th = anguloCamera(p), abs = Math.abs(th);
  const v = abs / (Math.PI / 4);
  if (Math.abs(v - st.vista) > 0.62) st.vista = Math.round(v);
  if (th > 0.12) st.esp = true; else if (th < -0.12) st.esp = false;
  const kSent = E.trabalhando || 'sentado', kAnda = E.andando || 'andando', kFest = E.terminou || 'comemorando';
  const resp = Math.sin((t / (3.6 * k)) * Math.PI * 2 + sd); // respiração
  let chave, esp = false, ancY = 0, zAlvo = 0, bob = 0, lift = 0.9, sombra = 1;
  const A = { sx: 1 + 0.004 * resp, sy: 1 + 0.012 * resp, maos: [[0, 0], [0, 0]], pes: [[0, 0], [0, 0]] };
  const naMesa = pose === 'parado' || pose === 'trabalhando' || pose === 'concluido' || pose === 'ouvindo';
  const festa = pose === 'concluido' && desde < TEMPO_COMEMORA && tem(p, kFest);
  if (naMesa && !festa && tem(p, kSent)) {
    // ---- SENTADO na cadeira (trabalhando digita; parado respira e olha em volta) ----
    chave = kSent; const e = p.s[kSent];
    ancY = Math.max(p.alturaAssento, (e.h - e.pe[1]) * e.mPorPx - 0.02);
    esp = e.espelhavel ? st.esp : false; lift = 0.3; sombra = 1.25;
    A.sy = 1 + 0.009 * resp;
    if (pose === 'trabalhando') {
      A.cab = 0.025 * rn(t * 0.45 * k, sd); A.cabY = -0.006 * (0.5 + 0.5 * Math.sin(t * 1.7 * k + sd));
      A.tronco = 0.012 * rn(t * 0.3, sd + 2);
      for (const lado of [0, 1]) { const f = t * 13 * k + sd + lado * Math.PI; A.maos[lado] = [0.0025 * Math.sin(f * 0.53), 0.007 * Math.max(0, Math.sin(f))]; }
      if (st.anterior !== 'trabalhando' && desde < 0.7) { const dcy = 1 - desde / 0.7; bob = 0.045 * Math.sin(desde * 9) * dcy; A.cab -= 0.09 * dcy * Math.max(0, Math.sin(desde * 9)); A.maos.forEach((q) => { q[1] += 0.03 * dcy; }); } // "susto" ao receber a tarefa
    } else if (pose === 'ouvindo') { // visita ou gerente por perto: concorda com a cabeça e gesticula de leve
      A.cab = 0.05 * Math.sin(t * 1.1 + sd); A.cabY = -0.007 * Math.abs(Math.sin(t * 3.6));
      A.maos[1] = [0.006 * Math.sin(t * 2.4), 0.012 * (0.5 + 0.5 * Math.sin(t * 3.0 + sd))];
    } else {
      A.cab = 0.06 * rn(t * 0.2 * k, sd); A.cabX = 0.004 * rn(t * 0.3, sd + 5); A.tronco = 0.01 * rn(t * 0.15, sd + 1);
      A.maos.forEach((q, lado) => { q[1] = 0.003 * Math.sin(t * 0.8 + lado + sd); });
    }
  } else if (festa) {
    // ---- COMEMORANDO em pé na frente da cadeira: punho pulsando + pulinho ----
    chave = kFest; zAlvo = 0.5; esp = p.s[kFest].espelhavel ? st.esp : false;
    bob = Math.max(0, Math.sin(desde * 7.5)) * 0.07 * Math.max(0, 1 - desde / TEMPO_COMEMORA);
    A.corpo = 0.03 * Math.sin(desde * 4.5); A.cab = 0.05 * Math.sin(desde * 4.5 + 1);
    A.maos = [[0.01 * Math.sin(desde * 9), 0.035 * Math.sin(desde * 9)], [0.01 * Math.sin(desde * 9 + 0.6), 0.035 * Math.sin(desde * 9 + 0.6)]];
  } else if (pose === 'andando') {
    // ---- ANDANDO: vista pela direção (8 direções) + pernas e braços alternados + sobe-desce ----
    const ph = p.ciclo * 0.6, s1 = Math.sin(ph);
    const va = abs < 0.44 ? 0 : abs < 2.0 ? 1 : abs < 2.8 ? 2 : 3; // frente · andando (lado) · 3/4 costas · costas
    if (va !== st.vistaAnda && Math.abs(abs - [0.22, 1.2, 2.4, 3.0][st.vistaAnda]) > 0.55) st.vistaAnda = va;
    bob = Math.abs(s1) * 0.03;
    if (st.vistaAnda === 1 && tem(p, kAnda)) {
      chave = kAnda; esp = st.esp !== (p.s[kAnda].olha === 'esquerda'); // imagem virada para a esquerda: inverte o espelho
      A.pes = [[0.045 * s1, 0.012 * Math.max(0, Math.cos(ph))], [-0.045 * s1, 0.012 * Math.max(0, -Math.cos(ph))]];
      A.maos = [[-0.035 * s1, 0.008 * Math.abs(s1)], [0.035 * s1, 0.008 * Math.abs(s1)]];
      A.corpo = 0.006 * Math.sin(ph * 2); A.cab = -A.corpo;
    } else {
      chave = st.vistaAnda === 0 ? 'frente' : st.vistaAnda === 2 ? 'tres_quartos_costas' : st.vistaAnda === 1 ? 'tres_quartos' : 'costas';
      esp = (st.vistaAnda === 0 || st.vistaAnda === 3) ? false : st.esp;
      A.pes = [[0, 0.035 * Math.max(0, s1)], [0, 0.035 * Math.max(0, -s1)]];
      A.maos = [[0.008 * s1, 0.014 * s1], [-0.008 * s1, -0.014 * s1]];
      A.corpo = 0.02 * s1; A.cab = -0.6 * A.corpo;
    }
    sombra = 0.95;
  } else {
    // ---- EM PÉ: vista pelo ângulo da câmera (5 imagens + espelho = 8 direções) ----
    const idx = Math.min(4, st.vista);
    chave = VISTAS[idx];
    if (!tem(p, chave)) chave = 'frente';
    esp = idx > 0 && idx < 4 ? st.esp : false;
    zAlvo = naMesa ? 0.5 : 0;
    A.corpo = 0.011 * Math.sin((t / (6.5 * k)) * Math.PI * 2 + sd * 1.3);
    A.cab = 0.045 * rn(t * 0.22 * k, sd) - A.corpo * 0.6;
    A.maos = [[0, -0.004 * resp], [0, -0.004 * resp]];
    if (pose === 'conversando') { // gesticula e concorda com a cabeça
      A.maos[1] = [0.012 * Math.sin(t * 2.3 + sd), 0.03 * (0.5 + 0.5 * Math.sin(t * 3.1 + sd))];
      A.maos[0] = [0, 0.012 * (0.5 + 0.5 * Math.sin(t * 2.2 + sd + 2))];
      A.cabY = -0.006 * Math.abs(Math.sin(t * 3.8)); A.cab += 0.03 * Math.sin(t * 1.3 + sd);
    } else if (pose === 'acenando') { // aceno curto
      A.maos[1] = [0.025 * Math.sin(t * 11), 0.06 + 0.02 * Math.sin(t * 11)];
      A.cab += 0.04;
    }
  }
  if (!tem(p, chave)) chave = 'frente';
  // ---- troca com cross-fade e posição ----
  const malha = trocar(p, chave, esp);
  p.fade = Math.min(1, p.fade + dt / TEMPO_FADE);
  const outra = p.malhas[1 - p.ativa];
  malha.material.opacity = p.fade;
  outra.material.opacity = 1 - p.fade; outra.visible = p.fade < 1;
  st.z += (zAlvo - st.z) * Math.min(1, dt * 5);
  malha.position.set(0, ancY + bob, st.z);
  malha.material.userData.u.uProf.value.set(lift, 0.22);
  aplicarOssos(p, malha, A);
  p.sombra.position.z = st.z; p.sombra.scale.set(0.8 * sombra, 0.55 * sombra, 1);
}

// etiqueta (nome, anel, balão) logo acima da cabeça NA TELA — o sprite cresce "para cima da tela", não para cima do mundo.
const _up = new THREE.Vector3(), _Y = new THREE.Vector3(0, 1, 0);
function posicaoRotulo(p, alvo) {
  const m = p.malhas[p.ativa], u = m.material.userData.u;
  if (!m.userData.chave || !CAMERA) { alvo.set(0, 1.9, 0); return alvo; }
  const g = p.raiz.parent;
  _up.setFromMatrixColumn(CAMERA.matrixWorld, 1).normalize().applyAxisAngle(_Y, -(g ? g.rotation.y : 0));
  const topo = (1 - u.uAnc.value.y) * u.uTam.value.y + 0.1;
  alvo.copy(m.position).addScaledVector(_up, topo);
  return alvo;
}
