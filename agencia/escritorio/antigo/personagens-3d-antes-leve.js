// PERSONAGENS 3D DAS FOLHAS (20/11/2026, OK do CEO) — modelos 3D com esqueleto e 7 animações, feitos a partir das folhas
// (escritorio/modelos/3d-folhas/<slug>/<slug>.glb; como foram feitos: modelos/3d-folhas/LEIA-ME.md).
// Mesma API do personagens-folhas.js (o escritório troca um pelo outro sem mudar a lógica):
//   carregarModelos() · criarPersonagem(slug, i, cor) · posar(p, pose, t, fase, dt) · definirCamera(camera)
//   · rostoDe(slug, expr) · expressoesDe(slug) · estados() · p.posicaoRotulo(vetor)
// Poses → animações do GLB:
//   'parado' / 'ouvindo' (na mesa)  → sentado (respirando, olhando em volta)
//   'trabalhando'                   → sentado_digitando, com o notebook no colo
//   'concluido'                     → levanta e COMEMORA ~6,5 s na frente da cadeira, depois senta de novo (rosto sorrindo)
//   'andando'                       → andando (velocidade das pernas acompanha a velocidade real do agente)
//   'em_pe' / 'acenando' / 'conversando' → parado em pé / acenando / conversando
// Quem não tem GLB pronto (prontos.json) cai no sprite das folhas (personagens-folhas.js), sem quebrar nada.
// ?bonecos=folhas na URL do escritório volta aos sprites das folhas para todos.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as FOLHAS from './personagens-folhas.js';

const BASE = '/modelos/3d-folhas';
const TEMPO_COMEMORA = 6.5;   // igual ao modo folhas
const FADE = 0.3;             // cross-fade entre animações (s)
const VEL_ANDAR_CLIP = 1.2;   // m/s em que a animação "andando" foi feita
const ASSENTO_CLIP = 0.49;    // altura do assento usada nas animações sentadas
const modelos = new Map();    // slug -> { gltf, rostos: {neutro, sorrindo} }

export const definirCamera = (c) => FOLHAS.definirCamera(c);
export const rostoDe = (slug, expr) => FOLHAS.rostoDe(slug, expr);
export const expressoesDe = (slug) => FOLHAS.expressoesDe(slug);
export const estados = () => FOLHAS.estados();
export const temModelo3d = (slug) => modelos.has(slug);

export async function carregarModelos(opcoes = {}) {
  await FOLHAS.carregarModelos(opcoes);            // painel (retratos/expressões) e reserva para quem não tem 3D
  let prontos = [];
  try { prontos = await fetch(`${BASE}/prontos.json`, { cache: 'no-store' }).then((r) => r.json()); } catch { /* sem 3D */ }
  const loader = new GLTFLoader(), tl = new THREE.TextureLoader();
  await Promise.all(prontos.map(async (slug) => {
    try {
      const gltf = await loader.loadAsync(`${BASE}/${slug}/${slug}.glb`);
      const rostos = {};
      await Promise.all(['sorrindo'].map(async (k) => {
        try {
          const t = await tl.loadAsync(`${BASE}/${slug}/${slug}-rosto-${k}.jpg`);
          t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = Math.min(8, opcoes.anisotropia || 4);
          rostos[k] = t;
        } catch { /* sem essa expressão */ }
      }));
      modelos.set(slug, { gltf, rostos });
    } catch (e) { console.warn(`Modelo 3D de ${slug} indisponível; usando o sprite da folha.`, e); }
  }));
}

function criarNotebook() {
  const g = new THREE.Group();
  const corpo = new THREE.MeshStandardMaterial({ color: 0x2b2f36, roughness: 0.45, metalness: 0.5 });
  const tela = new THREE.MeshStandardMaterial({ color: 0x0b1220, emissive: 0x3b82f6, emissiveIntensity: 0.55, roughness: 0.3 });
  const base = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.016, 0.22), corpo);
  const tampa = new THREE.Group();
  tampa.position.set(0, 0.008, 0.11);              // dobradiça na borda de longe (o personagem olha para +z)
  tampa.rotation.x = -0.32;                        // aberta, inclinada para trás
  const lid = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.21, 0.01), corpo); lid.position.set(0, 0.105, 0.005);
  const vidro = new THREE.Mesh(new THREE.PlaneGeometry(0.29, 0.18), tela); vidro.position.set(0, 0.105, -0.0005); vidro.rotation.y = Math.PI;
  tampa.add(lid, vidro); g.add(base, tampa);
  g.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  g.visible = false;
  return g;
}

export function criarPersonagem(slug, i, cor) {
  const m = modelos.get(slug);
  if (!m) { const p = FOLHAS.criarPersonagem(slug, i, cor); p.reserva = true; return p; }
  const raiz = new THREE.Group(), corpo = new THREE.Group();
  raiz.add(corpo);
  const cena = m.gltf.scene;
  corpo.add(cena);
  let pele = null, ossoCabeca = null; const maos = [];
  cena.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false;
      if (o.material && o.material.map && !pele) pele = o.material;
    }
    if (o.isBone && o.name === 'Head') ossoCabeca = o;
    if (o.isBone && (o.name === 'hand_l' || o.name === 'hand_r')) maos.push(o);
  });
  // altura do topo da cabeça (cabelo/chapéu) acima do osso da cabeça, medida na pose de repouso
  let topoCabeca = 0.3;
  if (ossoCabeca) {
    cena.updateMatrixWorld(true);
    const caixa = new THREE.Box3().setFromObject(cena), w0 = new THREE.Vector3();
    ossoCabeca.getWorldPosition(w0);
    topoCabeca = Math.max(0.15, caixa.max.y - w0.y);
  }
  const mixer = new THREE.AnimationMixer(cena);
  const acoes = {};
  for (const c of m.gltf.animations) acoes[c.name] = mixer.clipAction(c);
  // área de clique invisível (igual ao modo folhas)
  const alvo = new THREE.Mesh(new THREE.CapsuleGeometry(0.3, 0.95, 4, 8), new THREE.MeshBasicMaterial());
  alvo.position.y = 0.85; alvo.visible = false; raiz.add(alvo);
  // notebook no colo (aparece ao trabalhar): posição medida pelas mãos na animação "sentado_digitando"
  const note = criarNotebook(); corpo.add(note);
  if (acoes.sentado_digitando && maos.length === 2) {
    const a = acoes.sentado_digitando; a.play(); mixer.update(0.25);
    cena.updateMatrixWorld(true);
    const w = new THREE.Vector3(), soma = new THREE.Vector3();
    for (const b of maos) soma.add(b.getWorldPosition(w));
    soma.multiplyScalar(0.5);
    note.position.set(0, Math.max(ASSENTO_CLIP + 0.14, soma.y - 0.06), soma.z + 0.05);
    a.stop();
  }
  const p = { raiz, corpo, cena, mixer, acoes, pele, peleNeutra: pele ? pele.map : null, rostos: m.rostos, ossoCabeca, topoCabeca, note,
    partes: [alvo], ciclo: 0, slug, tresD: true, alturaAssento: 0.49,
    st: { pose: null, desde: 0, clip: null, z: 0, y: 0, vel: 0, px: null, pz: null } };
  p.posicaoRotulo = (v) => posicaoRotulo(p, v);
  tocar(p, 'sentado', 0);
  return p;
}

function tocar(p, nome, fade = FADE) {
  const st = p.st;
  if (st.clip === nome || !p.acoes[nome]) return;
  const nova = p.acoes[nome], velha = st.clip && p.acoes[st.clip];
  nova.reset(); nova.setEffectiveTimeScale(1); nova.setEffectiveWeight(1); nova.play();
  if (velha && fade > 0) velha.crossFadeTo(nova, fade, false);
  else if (velha) velha.stop();
  st.clip = nome;
}

export function posar(p, pose, t, fase, dt) {
  if (p.reserva) return FOLHAS.posar(p, pose, t, fase, dt);
  const st = p.st;
  dt = Math.min(Math.max(dt || 0.016, 0.001), 0.1);
  if (pose !== st.pose) { st.pose = pose; st.desde = t; }
  const desde = t - st.desde;
  const naMesa = pose === 'parado' || pose === 'trabalhando' || pose === 'concluido' || pose === 'ouvindo';
  const festa = pose === 'concluido' && desde < TEMPO_COMEMORA;
  let clip = 'parado', zAlvo = 0, yAlvo = 0;
  if (festa) { clip = 'comemorando'; zAlvo = 0.55; }
  else if (naMesa) { clip = pose === 'trabalhando' ? 'sentado_digitando' : 'sentado'; yAlvo = (p.alturaAssento || ASSENTO_CLIP) - ASSENTO_CLIP; }
  else if (pose === 'andando') clip = 'andando';
  else if (pose === 'acenando') clip = 'acenando';
  else if (pose === 'conversando') clip = 'conversando';
  // velocidade REAL (quanto o boneco andou de fato): os passos acompanham essa velocidade e, se ele está
  // empurrando uma parede/planta sem sair do lugar (gerente controlado), fica parado em vez de "andar no lugar".
  const g = p.raiz.parent;
  if (g) {
    let v = 0;
    if (st.px != null) { v = Math.hypot(g.position.x - st.px, g.position.z - st.pz) / dt; if (v > 8) v = 0; } // > 8 m/s = teletransporte
    st.px = g.position.x; st.pz = g.position.z;
    st.vel += (v - st.vel) * Math.min(1, dt * 8);
  }
  if (clip === 'andando' && g && st.vel < 0.12) clip = 'parado';
  tocar(p, clip);
  if (clip === 'andando' && p.acoes.andando) p.acoes.andando.setEffectiveTimeScale(THREE.MathUtils.clamp(st.vel / VEL_ANDAR_CLIP, 0.5, 3));
  st.z += (zAlvo - st.z) * Math.min(1, dt * 5);
  st.y += (yAlvo - st.y) * Math.min(1, dt * 8);
  p.corpo.position.set(0, st.y, st.z);
  p.note.visible = clip === 'sentado_digitando';
  if (p.pele) {
    const mapa = festa && p.rostos.sorrindo ? p.rostos.sorrindo : p.peleNeutra;
    if (p.pele.map !== mapa) { p.pele.map = mapa; p.pele.needsUpdate = true; }
  }
  p.mixer.update(dt);
}

// etiqueta (nome, anel de progresso, balão) logo acima da CABEÇA do 3D, em qualquer pose (sentado, em pé, comemorando)
const _w = new THREE.Vector3();
function posicaoRotulo(p, alvo) {
  const g = p.raiz.parent;
  if (!p.ossoCabeca || !g) { alvo.set(0, 1.9, 0); return alvo; }
  p.ossoCabeca.getWorldPosition(_w);
  g.updateMatrixWorld(true);
  g.worldToLocal(_w);
  alvo.set(_w.x, _w.y + p.topoCabeca + 0.06, _w.z);
  return alvo;
}
