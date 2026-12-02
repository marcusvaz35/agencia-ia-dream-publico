// Personagens 3D: modelos "Universal Base Characters" (Quaternius, CC0) em escritorio/modelos/.
// A roupa é pintada no corpo conforme o osso que move cada parte (tronco/braços = blusa,
// quadril/pernas = calça ou vestido, pés = sapato) com um leve volume de tecido.
// As poses (sentado digitando, parado, espreguiçando) são montadas direto no esqueleto.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as clonarComEsqueleto } from 'three/addons/utils/SkeletonUtils.js';

// corpo: 'm' ou 'f' · cabelo: Buns | Buzzed | BuzzedFemale | Long | SimpleParted
// Roupa social: terno (blazer) + camisa com colarinho e punho + gravata na cor do agente (opcional)
// + calça ou saia social (saia: true) + sapato.
export const VISUAL = {
  'gerente-geral':          { corpo: 'm', pele: '#d9a27c', cabelo: 'SimpleParted', corCabelo: '#17100b', cachos: true, bigode: true, cavanhaque: true,
                              terno: '#16181d', camisa: '#f5f5f4', gravata: '#f59e0b', sapato: '#0d0d0d' },
  'editor-viral-podcast':   { corpo: 'm', pele: '#f0c9a0', cabelo: 'SimpleParted', corCabelo: '#6b4423', barba: true, terno: '#5a4636', camisa: '#eef2f7', gravata: '#22a55a', sapato: '#3a2a1e' },
  desenvolvedor:            { corpo: 'm', pele: '#a8693d', cabelo: 'Buzzed',       corCabelo: '#141010', terno: '#1f2a44', camisa: '#cfe0f2', sapato: '#111111' },
  'web-designer':           { corpo: 'f', pele: '#f6d3b5', cabelo: 'Long',         corCabelo: '#a8432c', terno: '#e7dfd2', camisa: '#f2d4dc', baixo: '#e7dfd2', saia: true, sapato: '#c2185b' },
  copywriter:               { corpo: 'f', pele: '#d9a273', cabelo: 'Long',         corCabelo: '#2b1b12', terno: '#3b2d4f', camisa: '#f5f5f4', sapato: '#111111' },
  'especialista-instagram': { corpo: 'f', pele: '#f3d2b3', cabelo: 'Long',         corCabelo: '#e2bf72', terno: '#16181d', camisa: '#f5f5f4', saia: true, sapato: '#111111' },
  'social-media':           { corpo: 'f', pele: '#e0ac85', cabelo: 'Buns',         corCabelo: '#5a3520', terno: '#f5efe6', camisa: '#fb7185', baixo: '#1f2937', sapato: '#fb7185' },
  'editor-de-video':        { corpo: 'm', pele: '#c68a5c', cabelo: 'Buzzed',       corCabelo: '#120c08', barba: true, terno: '#24262c', camisa: '#1b1b1f', gravata: '#d946ef', sapato: '#f5f5f4' },
  'especialista-frases':    { corpo: 'm', pele: '#5c3a21', cabelo: 'Buzzed',       corCabelo: '#111111', barba: true, terno: '#5b6270', camisa: '#f5f5f4', gravata: '#14a39a', sapato: '#111111' },
  'dev-seguranca':          { corpo: 'm', pele: '#c98f5e', cabelo: 'SimpleParted', corCabelo: '#0f0f0f', terno: '#2b2f36', camisa: '#f5f5f4', gravata: '#d64545', sapato: '#111111' },
  'gestor-de-trafego':      { corpo: 'f', pele: '#8a5534', cabelo: 'BuzzedFemale', corCabelo: '#24160d', terno: '#1f3b57', camisa: '#f5f5f4', sapato: '#0f172a' },
  vendedor:                 { corpo: 'm', pele: '#f0c9a0', cabelo: 'SimpleParted', corCabelo: '#8a5a2b', barba: true, terno: '#1f2a44', camisa: '#f5f5f4', gravata: '#f07f2a', sapato: '#3a2a1e' },
  atendente:                { corpo: 'f', pele: '#6e4127', cabelo: 'Buns',         corCabelo: '#120c08', terno: '#2f4a3a', camisa: '#f5f5f4', saia: true, sapato: '#111111' },
  contador:                 { corpo: 'm', pele: '#f7dcc0', cabelo: 'SimpleParted', corCabelo: '#9a9a9a', terno: '#3a3f47', camisa: '#cfe0f2', gravata: '#e8b923', sapato: '#111111' },
  analista:                 { corpo: 'f', pele: '#b07548', cabelo: 'Buns',         corCabelo: '#3b2314', terno: '#5a2430', camisa: '#f5f5f4', baixo: '#2b2f36', sapato: '#1f2937' },
};
const PADRAO = { corpo: 'm', pele: '#d9a273', cabelo: 'SimpleParted', corCabelo: '#3b2314', top: '#94a3b8', baixo: '#374151', sapato: '#1f2937' };

const ARQ = {
  m: { gltf: 'modelos/corpo/Superhero_Male_FullBody.gltf', pele: 'modelos/corpo/T_Superhero_Male_Ligh.png' },
  f: { gltf: 'modelos/corpo/Superhero_Female_FullBody.gltf', pele: 'modelos/corpo/T_Superhero_Female_Light_BaseColor.png' },
};
const CABELOS = ['Buns', 'Buzzed', 'BuzzedFemale', 'Long', 'SimpleParted', 'Beard'];
const PELE_BASE = new THREE.Color('#f2cfae'); // tom médio da textura clara, para calcular o tom de cada pele

// grupos de ossos → partes do corpo
function grupoDoOsso(nome) {
  if (/^(spine|clavicle)/.test(nome)) return 0;   // tronco
  if (/^upperarm/.test(nome)) return 1;           // braço
  if (/^lowerarm/.test(nome)) return 2;           // antebraço
  if (/^(pelvis|root)/.test(nome)) return 3;      // quadril
  if (/^thigh/.test(nome)) return 4;              // coxa
  if (/^calf/.test(nome)) return 5;               // canela
  if (/^(foot|ball)/.test(nome)) return 6;        // pé
  return 7;                                       // pele: cabeça, pescoço, mãos
}
const N_GRUPOS = 8;

const bases = {};
const malhasCabelo = {};

export async function carregarModelos() {
  const loader = new GLTFLoader();
  const tl = new THREE.TextureLoader();
  const tarefas = ['m', 'f'].map(async (k) => {
    const [gltf, tex] = await Promise.all([loader.loadAsync(ARQ[k].gltf), tl.loadAsync(ARQ[k].pele)]);
    tex.flipY = false;
    tex.colorSpace = THREE.SRGBColorSpace;
    bases[k] = prepararBase(gltf.scene, tex);
  });
  for (const nome of CABELOS) {
    tarefas.push(loader.loadAsync(`modelos/cabelo/Hair_${nome}.gltf`).then((g) => {
      let malha = null;
      g.scene.traverse((o) => { if (o.isMesh && !malha) malha = o; });
      malha.updateMatrixWorld(true);
      malhasCabelo[nome] = malha;
    }));
  }
  await Promise.all(tarefas);
}

function prepararBase(cena, texPele) {
  cena.updateMatrixWorld(true);
  let corpo = null;
  cena.traverse((o) => {
    if (o.isSkinnedMesh && (!corpo || o.geometry.attributes.position.count > corpo.geometry.attributes.position.count)) corpo = o;
  });
  const geo = corpo.geometry;
  const ossos = corpo.skeleton.bones;
  const grupoIdx = ossos.map((b) => grupoDoOsso(b.name));
  const n = geo.attributes.position.count;
  const si = geo.attributes.skinIndex, sw = geo.attributes.skinWeight;
  const pesos = new Float32Array(n * N_GRUPOS);
  for (let v = 0; v < n; v++) {
    for (let j = 0; j < 4; j++) {
      const w = sw.getComponent(v, j);
      if (w > 0) pesos[v * N_GRUPOS + grupoIdx[si.getComponent(v, j)]] += w;
    }
  }
  // dados do esqueleto em repouso, no espaço do modelo
  const porNome = {};
  cena.traverse((o) => { if (o.isBone) porNome[o.name] = o; });
  const restQ = {}, restLocal = {}, restPos = {};
  for (const [nome, b] of Object.entries(porNome)) {
    restQ[nome] = b.getWorldQuaternion(new THREE.Quaternion());
    restLocal[nome] = b.quaternion.clone();
    restPos[nome] = b.getWorldPosition(new THREE.Vector3());
  }
  const filho = { thigh_l: 'calf_l', thigh_r: 'calf_r', calf_l: 'foot_l', calf_r: 'foot_r', upperarm_l: 'lowerarm_l', upperarm_r: 'lowerarm_r', lowerarm_l: 'hand_l', lowerarm_r: 'hand_r' };
  const restDir = {};
  for (const [a, b] of Object.entries(filho)) restDir[a] = restPos[b].clone().sub(restPos[a]).normalize();
  const cima = new THREE.Vector3(0, 1, 0);
  const frente = restPos.ball_l.clone().sub(restPos.foot_l).setY(0).normalize();
  const esquerda = restPos.upperarm_l.clone().sub(restPos.upperarm_r).setY(0).normalize();
  // quaternion do pai do osso "root" (nó da armação), fixo
  const pais = {};
  for (const [nome, b] of Object.entries(porNome)) pais[nome] = b.parent?.isBone ? b.parent.name : null;
  const paiFixoQ = porNome.root.parent.getWorldQuaternion(new THREE.Quaternion());
  // posição de cada vértice em repouso (para desenhar camisa, gravata e punhos)
  const pos = geo.attributes.position, posModelo = new Float32Array(n * 3), _p = new THREE.Vector3();
  for (let v = 0; v < n; v++) {
    _p.fromBufferAttribute(pos, v).applyMatrix4(corpo.matrixWorld);
    posModelo[v * 3] = _p.x; posModelo[v * 3 + 1] = _p.y; posModelo[v * 3 + 2] = _p.z;
  }
  // centro dos olhos: referência para posicionar bigode e cavanhaque
  let olhos = null;
  cena.traverse((o) => { if (o.isMesh && /eye/i.test(o.material.name) && !/brow/i.test(o.name)) olhos = o; });
  const caixaOlhos = new THREE.Box3().setFromObject(olhos, true);
  return { cena, nomeCorpo: corpo.name, pesos, posModelo, texPele, restQ, restLocal, restDir, restPos, pais, paiFixoQ, cima, frente, esquerda,
    alturaPelve: restPos.pelvis.y, cabecaPos: restPos.Head.clone(), centroOlhos: caixaOlhos.getCenter(new THREE.Vector3()), frenteOlhos: caixaOlhos.max.clone() };
}

function materialCabelo(base, cor) {
  const m = base.clone();
  m.color = new THREE.Color(cor).multiplyScalar(1.9);
  m.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', `
      #ifdef USE_MAP
        vec4 texCabelo = texture2D( map, vMapUv );
        float lum = dot( texCabelo.rgb, vec3( 0.299, 0.587, 0.114 ) );
        diffuseColor.rgb *= vec3( lum );
      #endif`);
  };
  m.customProgramCacheKey = () => 'cabelo-tingido';
  return m;
}

function materialCorpo(base, v, texPele) {
  const m = base.clone();
  m.map = texPele;
  const alvo = new THREE.Color(v.pele);
  m.color = new THREE.Color(Math.min(1.25, alvo.r / PELE_BASE.r), Math.min(1.25, alvo.g / PELE_BASE.g), Math.min(1.25, alvo.b / PELE_BASE.b));
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uInflar = { value: 0.007 };
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec4 aRoupa;\nvarying vec4 vRoupa;\nuniform float uInflar;')
      .replace('#include <skinning_vertex>', '#include <skinning_vertex>\nvRoupa = aRoupa;\ntransformed += normalize( objectNormal ) * smoothstep( 0.3, 0.7, aRoupa.a ) * uInflar;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec4 vRoupa;')
      .replace('#include <map_fragment>', '#include <map_fragment>\nfloat cobre = smoothstep( 0.4, 0.6, vRoupa.a );\ndiffuseColor.rgb = mix( diffuseColor.rgb, vRoupa.rgb, cobre );')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix( roughnessFactor, 0.92, smoothstep( 0.4, 0.6, vRoupa.a ) );')
      .replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize( mix( normal, nonPerturbedNormal, smoothstep( 0.4, 0.6, vRoupa.a ) * 0.85 ) );');
  };
  m.customProgramCacheKey = () => 'corpo-com-roupa';
  return m;
}

function atributoRoupa(base, v) {
  const social = !!v.terno;
  const top = new THREE.Color(social ? v.terno : v.top);
  const baixo = new THREE.Color(v.vestido ? v.top : (v.baixo || v.terno));
  const sapato = new THREE.Color(v.sapato);
  const camisa = new THREE.Color(v.camisa || '#f5f5f4');
  const gravata = v.gravata ? new THREE.Color(v.gravata) : null;
  const pernaNua = v.vestido || v.saia;
  // [cobertura, cor] de cada grupo: tronco, braço, antebraço, quadril, coxa, canela, pé, pele
  const g = [
    [1, top], [1, top], [social || v.mangaLonga ? 1 : 0, top], [1, baixo], [1, baixo], [pernaNua ? 0 : 1, baixo], [1, sapato], [0, top],
  ];
  const n = base.pesos.length / N_GRUPOS;
  const arr = new Float32Array(n * 4);
  const rp = base.restPos, s = base.esquerda, f = base.frente;
  const yGola = rp.neck_01.y, yV = yGola - 0.24; // decote em V do blazer
  const centro = rp.spine_03, maoL = rp.hand_l, maoR = rp.hand_r;
  const p = new THREE.Vector3(), d = new THREE.Vector3();
  const pinta = (i, cor) => { arr[i * 4] = cor.r; arr[i * 4 + 1] = cor.g; arr[i * 4 + 2] = cor.b; arr[i * 4 + 3] = 1; };
  for (let i = 0; i < n; i++) {
    let r = 0, gg = 0, b = 0, soma = 0;
    for (let k = 0; k < N_GRUPOS; k++) {
      const w = base.pesos[i * N_GRUPOS + k] * g[k][0];
      if (w > 0) { r += g[k][1].r * w; gg += g[k][1].g * w; b += g[k][1].b * w; soma += w; }
    }
    if (soma > 0) { arr[i * 4] = r / soma; arr[i * 4 + 1] = gg / soma; arr[i * 4 + 2] = b / soma; }
    arr[i * 4 + 3] = soma;
    if (!social) continue;
    const pesoTronco = base.pesos[i * N_GRUPOS] , pesoAnte = base.pesos[i * N_GRUPOS + 2];
    p.fromArray(base.posModelo, i * 3);
    if (pesoTronco > 0.5) {
      const lat = d.copy(p).sub(centro).dot(s), fr = d.copy(p).sub(centro).dot(f);
      const distPescoco = Math.hypot(p.x - rp.neck_01.x, p.z - rp.neck_01.z);
      if (p.y > yGola - 0.03 && p.y < yGola + 0.06 && distPescoco < 0.078) { pinta(i, camisa); continue; } // colarinho
      if (fr > 0.03 && p.y > yV && p.y < yGola) {
        const meiaLargura = 0.008 + (p.y - yV) * 0.3;
        if (gravata && Math.abs(lat) < 0.014 + (p.y > yGola - 0.06 ? 0.005 : 0)) { pinta(i, gravata); continue; }
        if (Math.abs(lat) < meiaLargura) { pinta(i, camisa); continue; }
      }
    }
    if (pesoAnte > 0.3 && (p.distanceTo(maoL) < 0.055 || p.distanceTo(maoR) < 0.055)) pinta(i, camisa); // punho da camisa
  }
  return new THREE.BufferAttribute(arr, 4);
}

// cachos, bigode e cavanhaque feitos sob medida (o pacote grátis não traz esses estilos)
function adicionarDetalhesRosto(cena, base, v, cabeca) {
  const cor = new THREE.MeshStandardMaterial({ color: v.corCabelo, roughness: 0.65 });
  const pecas = [];
  const { centroOlhos: c, frenteOlhos: fo, cima: u, frente: f, esquerda: s } = base;
  const rostoFrente = fo.clone().sub(c).dot(f); // quanto os olhos estão à frente do centro
  const ponto = (lat, alto, frente) => c.clone().addScaledVector(s, lat).addScaledVector(u, alto).addScaledVector(f, frente);
  if (v.cachos) {
    const fonte = malhasCabelo[v.cabelo];
    const caixa = new THREE.Box3().setFromBufferAttribute(fonte.geometry.attributes.position).applyMatrix4(fonte.matrixWorld);
    const meio = caixa.getCenter(new THREE.Vector3()), tam = caixa.getSize(new THREE.Vector3());
    let semente = 7;
    const rnd = () => ((semente = (semente * 16807) % 2147483647) / 2147483647);
    const geo = new THREE.SphereGeometry(1, 10, 8);
    for (let i = 0, feitos = 0; feitos < 60 && i < 600; i++) {
      const dir = new THREE.Vector3(rnd() * 2 - 1, rnd() * 1.2 - 0.2, rnd() * 2 - 1).normalize();
      const frenteDir = dir.dot(f), alturaDir = dir.y;
      if (frenteDir > 0.35 && alturaDir < 0.55) continue; // deixa testa e rosto livres
      if (alturaDir < -0.05) continue; // cachos só no alto e nas laterais
      const m = new THREE.Mesh(geo, cor);
      const raio = 0.018 + rnd() * 0.011;
      m.scale.setScalar(raio);
      m.position.copy(meio).add(new THREE.Vector3(dir.x * tam.x * 0.5, dir.y * tam.y * 0.5 + 0.012, dir.z * tam.z * 0.5)).addScaledVector(dir, 0.006);
      pecas.push(m);
      feitos++;
    }
  }
  if (v.bigode) {
    for (const lado of [-1, 1]) {
      const m = new THREE.Mesh(new THREE.CapsuleGeometry(0.0085, 0.032, 4, 8), cor);
      m.position.copy(ponto(lado * 0.019, -0.06, rostoFrente + 0.01));
      m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), s.clone().multiplyScalar(lado).addScaledVector(u, -0.35).normalize());
      pecas.push(m);
      const ponta = new THREE.Mesh(new THREE.SphereGeometry(0.0075, 8, 6), cor); // pontas curvadas para cima
      ponta.position.copy(ponto(lado * 0.042, -0.064, rostoFrente + 0.0));
      pecas.push(ponta);
    }
  }
  if (v.cavanhaque) {
    const m = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), cor);
    m.scale.set(0.024, 0.03, 0.016);
    m.position.copy(ponto(0, -0.122, rostoFrente - 0.006));
    pecas.push(m);
    const tufo = new THREE.Mesh(new THREE.SphereGeometry(1, 10, 8), cor);
    tufo.scale.set(0.008, 0.008, 0.005);
    tufo.position.copy(ponto(0, -0.093, rostoFrente + 0.002));
    pecas.push(tufo);
  }
  for (const m of pecas) { m.castShadow = true; cena.add(m); }
  cena.updateMatrixWorld(true);
  for (const m of pecas) cabeca.attach(m);
}

export function criarPersonagem(slug) {
  const v = { ...PADRAO, ...(VISUAL[slug] || {}) };
  const base = bases[v.corpo];
  const cena = clonarComEsqueleto(base.cena);
  cena.updateMatrixWorld(true);
  const ossos = {};
  cena.traverse((o) => {
    if (o.isBone) ossos[o.name] = o;
    if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; }
    if (o.isSkinnedMesh && o.name === base.nomeCorpo) {
      o.geometry = o.geometry.clone();
      o.geometry.setAttribute('aRoupa', atributoRoupa(base, v));
      o.material = materialCorpo(o.material, v, base.texPele);
    } else if (o.isMesh && /hair|brow/i.test(o.material.name + o.name)) {
      o.material = materialCabelo(o.material, v.corCabelo);
    }
  });
  // cabelo e barba presos ao osso da cabeça
  const cabeca = ossos.Head;
  for (const nome of [v.cabelo, v.barba ? 'Beard' : null].filter(Boolean)) {
    const fonte = malhasCabelo[nome];
    if (!fonte) continue;
    const c = new THREE.Mesh(fonte.geometry, materialCabelo(fonte.material, v.corCabelo));
    c.applyMatrix4(fonte.matrixWorld);
    c.castShadow = true;
    cena.add(c);
    cena.updateMatrixWorld(true);
    cabeca.attach(c);
  }
  adicionarDetalhesRosto(cena, base, v, cabeca);
  // corpo virado para +z e abaixado até o assento da cadeira
  const raiz = new THREE.Group();
  cena.rotation.y = Math.atan2(-base.frente.x, base.frente.z);
  cena.position.y = 0.58 - base.alturaPelve;
  raiz.add(cena);
  // área de clique invisível
  const alvo = new THREE.Mesh(new THREE.CapsuleGeometry(0.32, 0.9, 4, 8), new THREE.MeshBasicMaterial());
  alvo.position.y = 0.9;
  alvo.visible = false;
  raiz.add(alvo);
  return { raiz, partes: [alvo], base, ossos, modeloQ: {} };
}

// ---------- poses ----------
const ORDEM_OSSOS = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head',
  'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r',
  'thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r'];
const _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), _inv = new THREE.Quaternion(), _v = new THREE.Vector3();

export function posar(p, pose, t, fase, dt) {
  const b = p.base;
  const k = Math.min(1, dt * 5);
  const dir = (lateral, cima, frente, lado) => _v.copy(b.esquerda).multiplyScalar(lateral * lado).addScaledVector(b.cima, cima).addScaledVector(b.frente, frente).normalize();
  const alvos = {};
  const porDirecao = (nome, d) => { alvos[nome] = new THREE.Quaternion().setFromUnitVectors(b.restDir[nome], d).multiply(b.restQ[nome]); };

  let inclina = -0.02, guinada = 0, aceno = 0;
  for (const [lado, s] of [[1, 'l'], [-1, 'r']]) {
    porDirecao(`thigh_${s}`, dir(0.06, -0.17, 1, lado));
    porDirecao(`calf_${s}`, dir(0.02, -1, 0.1, lado));
    if (pose === 'trabalhando') {
      porDirecao(`upperarm_${s}`, dir(0.14, -0.72, 0.6, lado));
      porDirecao(`lowerarm_${s}`, dir(-0.32, -0.12 + Math.sin(t * 15 + fase + lado * 1.9) * 0.07, 0.95, lado));
    } else if (pose === 'concluido') {
      porDirecao(`upperarm_${s}`, dir(0.6, 0.78, -0.15, lado));
      porDirecao(`lowerarm_${s}`, dir(-0.8, 0.12, -0.55, lado));
    } else {
      porDirecao(`upperarm_${s}`, dir(0.12, -0.95, 0.2, lado));
      porDirecao(`lowerarm_${s}`, dir(-0.25, -0.5, 0.85, lado));
    }
  }
  if (pose === 'trabalhando') { inclina = 0.1; guinada = Math.sin(t * 0.7 + fase) * 0.1; aceno = 0.12 + Math.sin(t * 1.3 + fase) * 0.03; }
  else if (pose === 'concluido') { inclina = -0.14; aceno = -0.2; }
  else { guinada = Math.sin(t * 0.45 + fase) * 0.5; aceno = Math.sin(t * 0.8 + fase) * 0.06; }
  inclina += Math.sin(t * 1.8 + fase) * 0.01; // respiração
  _q.setFromUnitVectors(b.cima, _v.copy(b.cima).multiplyScalar(Math.cos(inclina)).addScaledVector(b.frente, Math.sin(inclina)));
  alvos.spine_01 = _q.clone().multiply(b.restQ.spine_01);
  _q.setFromAxisAngle(b.cima, guinada);
  _q2.setFromUnitVectors(b.frente, _v.copy(b.frente).multiplyScalar(Math.cos(aceno)).addScaledVector(b.cima, -Math.sin(aceno)));
  alvos.Head = _q.clone().multiply(_q2).multiply(b.restQ.Head);

  // aplica de cima para baixo: rotação local = (pai no modelo)^-1 × alvo no modelo
  const mq = p.modeloQ;
  for (const nome of ORDEM_OSSOS) {
    const osso = p.ossos[nome];
    if (!osso) continue;
    const pai = b.pais[nome];
    const paiQ = (pai && mq[pai]) || (pai ? b.restQ[pai] : b.paiFixoQ);
    if (alvos[nome]) {
      _inv.copy(paiQ).invert();
      _q.copy(_inv).multiply(alvos[nome]);
      osso.quaternion.slerp(_q, k);
    } else {
      osso.quaternion.copy(b.restLocal[nome]);
    }
    mq[nome] = (mq[nome] || new THREE.Quaternion()).copy(paiQ).multiply(osso.quaternion);
  }
}
