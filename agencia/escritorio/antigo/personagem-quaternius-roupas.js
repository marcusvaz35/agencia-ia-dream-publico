// Personagens 3D: modelos "Universal Base Characters" (Quaternius, CC0) em escritorio/modelos/.
//
// ROUPAS (geometria de verdade, não pintura; look casual/streetwear, e casaca + colete no gerente): casaco (zíper, bomber,
// moletom, cardigã, blazer, casaca), capuz, camiseta/camisa, colete, laço, calça (reta, jeans, cargo, jogger, legging, short,
// saia, vestido), meias, cinto, tênis/bota/sapato social, óculos, fone, boné, gorro, relógio, corrente, alça de mochila
// são malhas "skinned" geradas uma vez por tipo de corpo a partir dos triângulos do próprio corpo
// (casca empurrada ao longo da normal) e compartilhadas entre os personagens; só materiais/cores mudam.
// O corpo por baixo é só pele (rosto, pescoço, mãos). Texturas de tecido são procedurais (canvas).
//
// MOVIMENTO: esqueleto procedural com parâmetros suavizados (molas amortecidas) — andar com quadril,
// contra-rotação do tronco e braços, calcanhar→ponta do pé; parado com respiração, troca de apoio,
// olhar e gestos; sentado digitando, recostando, apoiando o queixo; transições levantar/sentar.
//
// API (não mudou): carregarModelos(), criarPersonagem(slug), posar(p, pose, t, fase, dt), VISUAL.
// POSES: 'parado' | 'trabalhando' | 'concluido' (sentado) · 'em_pe' | 'andando' (em pé)
//   novas (em pé): 'conversando' (gesticula), 'apontando' (braço direito aponta), 'olhando_janela' (olha para o lado)
// p.ciclo : avança com a distância andada (como antes: += dt*vel*6.2); a fase do passo é integrada por dentro.
// p.vel   : velocidade em m/s (opcional; padrão 1,4; se não vier, é estimada pela variação de p.ciclo).
//           ~1,4 caminhada · 2,5 passo rápido · 3,5+ corrida (mais inclinação, passada longa, cotovelos a 90°).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as clonarComEsqueleto } from 'three/addons/utils/SkeletonUtils.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// corpo: 'm' ou 'f' · cabelo: Buns | Buzzed | BuzzedFemale | Long | SimpleParted
// Campos de roupa: camiseta (cor) · casaco {tipo,cor,capuz,ribana} · capuzCor · camisa/colete/laco (gerente) ·
// baixo {tipo,cor,cinto,detalhe,ribana} · vestido (cor) · meia {tipo,cor} · sapato {tipo,cor,sola,detalhe,cadarco} ·
// acess {oculos,corArmacao,corLente,fone,beanie,bone,corrente,relogio,mochila}.
export const VISUAL = {
  // gerente: casaca longa grafite + colete + camisa branca de gola alta + laço + calça chocolate + sapato social
  'gerente-geral':          { corpo: 'm', pele: '#d9a27c', cabelo: 'SimpleParted', corCabelo: '#4a3426',
                              casaco: { tipo: 'casaca', cor: '#2b2a2f' }, colete: '#1e1c20', camisa: '#f3f2ee', laco: '#17161a',
                              baixo: { tipo: 'reta', cor: '#3a2820', dentro: true },
                              sapato: { tipo: 'social', cor: '#141416', sola: '#0c0c0e' } },
  // homens: estilos das 3 referências (fone/beanie, bomber + moletom + cargo, conjunto amarelo)
  'editor-de-video':        { corpo: 'm', pele: '#c68a5c', cabelo: 'Buzzed', corCabelo: '#120c08', barba: true, camiseta: '#f4f4f2',
                              casaco: { tipo: 'bomber', cor: '#17171b' }, capuzCor: '#f07a1a',
                              baixo: { tipo: 'cargo', cor: '#1f7f86' },
                              sapato: { tipo: 'tenisAlto', cor: '#e9e9e7', sola: '#f4f4f2', detalhe: '#9aa0a8' }, acess: { corrente: true } },
  desenvolvedor:            { corpo: 'm', pele: '#a8693d', cabelo: 'Buzzed', corCabelo: '#141010', camiseta: '#c9ccd1',
                              casaco: { tipo: 'zip', cor: '#f2b705', capuz: true, ribana: '#e89d00' },
                              baixo: { tipo: 'jogger', cor: '#f08a24' },
                              sapato: { tipo: 'tenis', cor: '#d8cbb0', sola: '#efe9dc', detalhe: '#c4b594' }, acess: { oculos: 'grau', relogio: true } },
  'editor-viral-podcast':   { corpo: 'm', pele: '#f0c9a0', cabelo: 'SimpleParted', corCabelo: '#6b4423', barba: true,
                              casaco: { tipo: 'moletom', cor: '#2f8f57', capuz: true },
                              baixo: { tipo: 'jeans', cor: '#3a5a8a' },
                              sapato: { tipo: 'tenis', cor: '#f1f1ee', sola: '#f4f4f2', detalhe: '#22a55a' }, acess: { fone: '#1a1a1e' } },
  'especialista-frases':    { corpo: 'm', pele: '#5c3a21', cabelo: 'Buzzed', corCabelo: '#111111', barba: true,
                              casaco: { tipo: 'moletom', cor: '#1e2a4a', capuz: true },
                              baixo: { tipo: 'jogger', cor: '#8a8f98' },
                              sapato: { tipo: 'tenis', cor: '#f5f5f4', sola: '#f4f4f2', detalhe: '#2a4a9a' }, acess: { bone: '#2a3b66' } },
  'dev-seguranca':          { corpo: 'm', pele: '#c98f5e', cabelo: 'SimpleParted', corCabelo: '#0f0f0f', camiseta: '#2a2a30',
                              casaco: { tipo: 'zip', cor: '#141417', capuz: true, ribana: '#1c1c20' },
                              baixo: { tipo: 'cargo', cor: '#262b2e', detalhe: '#d64545' },
                              sapato: { tipo: 'tenisAlto', cor: '#151517', sola: '#d64545', detalhe: '#151517', cadarco: '#d64545' } },
  vendedor:                 { corpo: 'm', pele: '#f0c9a0', cabelo: 'SimpleParted', corCabelo: '#8a5a2b', barba: true, camiseta: '#f5f5f4',
                              casaco: { tipo: 'blazer', cor: '#e8782a' },
                              baixo: { tipo: 'jeans', cor: '#3b5b8c', cinto: '#6b4423' },
                              sapato: { tipo: 'tenis', cor: '#f5f5f4', sola: '#f4f4f2', detalhe: '#e8782a' } },
  contador:                 { corpo: 'm', pele: '#f7dcc0', cabelo: 'SimpleParted', corCabelo: '#9a9a9a', camiseta: '#cfe0f2',
                              casaco: { tipo: 'cardiga', cor: '#7b8088' },
                              baixo: { tipo: 'reta', cor: '#b9a888', cinto: '#4a3424' },
                              sapato: { tipo: 'tenis', cor: '#8b6b4a', sola: '#e9e2d4', detalhe: '#6e5238' }, acess: { oculos: 'grau', corArmacao: '#2a2a2e' } },
  // mulheres: estilos das referências (zíper preto + jeans + Converse, moletom branco + legging + bota, moletom laranja + boné + short, blazer turquesa + vestido)
  'especialista-instagram': { corpo: 'f', pele: '#f3d2b3', cabelo: 'Long', corCabelo: '#e2bf72', camiseta: '#f5f5f4',
                              casaco: { tipo: 'zip', cor: '#18181c', capuz: true, ribana: '#222226' },
                              baixo: { tipo: 'jeans', cor: '#3f6aa8', cinto: '#6b4423' },
                              sapato: { tipo: 'tenisAlto', cor: '#151517', sola: '#f4f4f2', detalhe: '#f4f4f2', cadarco: '#f4f4f2' } },
  'web-designer':           { corpo: 'f', pele: '#f6d3b5', cabelo: 'Long', corCabelo: '#a8432c',
                              casaco: { tipo: 'moletom', cor: '#f07a2a', capuz: true },
                              baixo: { tipo: 'short', cor: '#b79ae0' }, meia: { tipo: 'meia3', cor: '#cdb8f0' },
                              sapato: { tipo: 'tenis', cor: '#f5f5f4', sola: '#f4f4f2', detalhe: '#e9e9e7' }, acess: { bone: '#f07a2a' } },
  copywriter:               { corpo: 'f', pele: '#d9a273', cabelo: 'Long', corCabelo: '#2b1b12', camiseta: '#f2f2f0',
                              casaco: { tipo: 'zip', cor: '#e6e3dd', capuz: true, ribana: '#d3cfc7' },
                              baixo: { tipo: 'legging', cor: '#6b4a36' },
                              sapato: { tipo: 'bota', cor: '#7a3a2a', sola: '#4a2a22' } },
  'social-media':           { corpo: 'f', pele: '#e0ac85', cabelo: 'Buns', corCabelo: '#5a3520',
                              casaco: { tipo: 'moletom', cor: '#f48fb1', capuz: true },
                              baixo: { tipo: 'jeans', cor: '#9db8d9' },
                              sapato: { tipo: 'tenis', cor: '#f5f5f4', sola: '#f4f4f2', detalhe: '#fb7185' } },
  'gestor-de-trafego':      { corpo: 'f', pele: '#8a5534', cabelo: 'BuzzedFemale', corCabelo: '#24160d',
                              casaco: { tipo: 'blazer', cor: '#12a4a4' }, vestido: '#8a8d93',
                              sapato: { tipo: 'tenisAlto', cor: '#eeeeec', sola: '#f4f4f2', detalhe: '#d0d0d0' }, acess: { oculos: 'grau', corArmacao: '#12a4a4' } },
  atendente:                { corpo: 'f', pele: '#6e4127', cabelo: 'Buns', corCabelo: '#120c08', camiseta: '#f5f5f4',
                              casaco: { tipo: 'cardiga', cor: '#3f7a52' },
                              baixo: { tipo: 'saia', cor: '#35435a' },
                              sapato: { tipo: 'tenis', cor: '#f5f5f4', sola: '#f4f4f2', detalhe: '#3f7a52' } },
  analista:                 { corpo: 'f', pele: '#b07548', cabelo: 'Buns', corCabelo: '#3b2314', camiseta: '#e9e4ee',
                              casaco: { tipo: 'bomber', cor: '#5a2433' },
                              baixo: { tipo: 'reta', cor: '#17171a' },
                              sapato: { tipo: 'tenis', cor: '#f5f5f4', sola: '#f4f4f2', detalhe: '#5a2433' } },
};
const PADRAO = { corpo: 'm', pele: '#d9a273', cabelo: 'SimpleParted', corCabelo: '#3b2314', camiseta: '#f5f5f4',
  baixo: { tipo: 'reta', cor: '#374151' }, sapato: { tipo: 'tenis', cor: '#f5f5f4' } };

const ARQ = {
  m: { gltf: 'modelos/corpo/Superhero_Male_FullBody.gltf', pele: 'modelos/corpo/T_Superhero_Male_Ligh.png' },
  f: { gltf: 'modelos/corpo/Superhero_Female_FullBody.gltf', pele: 'modelos/corpo/T_Superhero_Female_Light_BaseColor.png' },
};
const CABELOS = ['Buns', 'Buzzed', 'BuzzedFemale', 'Long', 'SimpleParted', 'Beard'];
const PELE_BASE = new THREE.Color('#f2cfae'); // tom médio da textura clara, para calcular o tom de cada pele

// grupos de ossos → partes do corpo (usados para escolher onde cada roupa fica)
function grupoDoOsso(nome) {
  if (/^(spine|clavicle)/.test(nome)) return 0;   // tronco
  if (/^upperarm/.test(nome)) return 1;           // braço
  if (/^lowerarm/.test(nome)) return 2;           // antebraço
  if (/^(pelvis|root)/.test(nome)) return 3;      // quadril
  if (/^thigh/.test(nome)) return 4;              // coxa
  if (/^calf/.test(nome)) return 5;               // canela
  if (/^(foot|ball)/.test(nome)) return 6;        // pé
  return 7;                                       // cabeça, pescoço, mãos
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
    bases[k] = prepararBase(gltf.scene, tex, k);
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

function prepararBase(cena, texPele, sexo) {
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
  const pais = {};
  for (const [nome, b] of Object.entries(porNome)) pais[nome] = b.parent?.isBone ? b.parent.name : null;
  const paiFixoQ = porNome.root.parent.getWorldQuaternion(new THREE.Quaternion());
  // posição e normal de cada vértice em repouso (espaço do modelo)
  const pos = geo.attributes.position, nor = geo.attributes.normal;
  const posModelo = new Float32Array(n * 3), norModelo = new Float32Array(n * 3), _p = new THREE.Vector3();
  const mN = new THREE.Matrix3().getNormalMatrix(corpo.matrixWorld);
  for (let v = 0; v < n; v++) {
    _p.fromBufferAttribute(pos, v).applyMatrix4(corpo.matrixWorld);
    posModelo[v * 3] = _p.x; posModelo[v * 3 + 1] = _p.y; posModelo[v * 3 + 2] = _p.z;
    _p.fromBufferAttribute(nor, v).applyMatrix3(mN).normalize();
    norModelo[v * 3] = _p.x; norModelo[v * 3 + 1] = _p.y; norModelo[v * 3 + 2] = _p.z;
  }
  const indice = geo.index.array;
  // malha de repouso (só para lançar raios e achar a superfície do corpo ao desenhar gravata, colarinho, cinto)
  const gR = new THREE.BufferGeometry();
  gR.setAttribute('position', new THREE.BufferAttribute(posModelo, 3));
  gR.setIndex(new THREE.BufferAttribute(indice, 1));
  const malhaRepouso = new THREE.Mesh(gR, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
  malhaRepouso.updateMatrixWorld(true);
  // índice de osso/peso de cada vértice (para as roupas herdarem a deformação)
  const skinI = si.array, skinW = sw.array;
  // parâmetro t ao longo do antebraço (0 = cotovelo, 1 = pulso), para cortar manga e punho
  const tAnte = new Float32Array(n);
  for (let v = 0; v < n; v++) {
    if (pesos[v * N_GRUPOS + 2] < 0.3) continue;
    const s = posModelo[v * 3] > 0 ? 'l' : 'r';
    const e = restPos[`lowerarm_${s}`], m = restPos[`hand_${s}`];
    const ax = m.clone().sub(e);
    tAnte[v] = _p.set(posModelo[v * 3], posModelo[v * 3 + 1], posModelo[v * 3 + 2]).sub(e).dot(ax) / ax.lengthSq();
  }
  // parâmetro t ao longo do braço (0 = ombro, 1 = cotovelo), para a manga curta da camiseta
  const tBraco = new Float32Array(n);
  for (let v = 0; v < n; v++) {
    if (pesos[v * N_GRUPOS + 1] < 0.3) continue;
    const s = posModelo[v * 3] > 0 ? 'l' : 'r';
    const e = restPos[`upperarm_${s}`], m = restPos[`lowerarm_${s}`];
    const ax = m.clone().sub(e);
    tBraco[v] = _p.set(posModelo[v * 3], posModelo[v * 3 + 1], posModelo[v * 3 + 2]).sub(e).dot(ax) / ax.lengthSq();
  }
  // medidas da cabeça (para boné, gorro, fone)
  let hMaxX = 0, hTop = 0, hMinZ = 9, hMaxZ = -9;
  for (let v = 0; v < n; v++) {
    if (posModelo[v * 3 + 1] > 1.57 && Math.abs(posModelo[v * 3]) < 0.16) {
      hMaxX = Math.max(hMaxX, Math.abs(posModelo[v * 3])); hTop = Math.max(hTop, posModelo[v * 3 + 1]);
      hMinZ = Math.min(hMinZ, posModelo[v * 3 + 2]); hMaxZ = Math.max(hMaxZ, posModelo[v * 3 + 2]);
    }
  }
  const cab = { rx: hMaxX, ry: 0.118, cy: hTop - 0.118, cz: (hMinZ + hMaxZ) / 2, rz: (hMaxZ - hMinZ) / 2 * 0.97 };
  // centro dos olhos: referência para posicionar bigode e cavanhaque
  let olhos = null;
  cena.traverse((o) => { if (o.isMesh && /eye/i.test(o.material.name) && !/brow/i.test(o.name)) olhos = o; });
  const caixaOlhos = new THREE.Box3().setFromObject(olhos, true);
  const invCorpo = corpo.matrixWorld.clone().invert();
  return { cena, sexo, nomeCorpo: corpo.name, n, pesos, posModelo, norModelo, indice, skinI, skinW, tAnte, tBraco, cab, malhaRepouso, invCorpo, geoCache: {},
    texPele, restQ, restLocal, restDir, restPos, pais, paiFixoQ, cima, frente, esquerda,
    alturaPelve: restPos.pelvis.y, cabecaPos: restPos.Head.clone(), centroOlhos: caixaOlhos.getCenter(new THREE.Vector3()), frenteOlhos: caixaOlhos.max.clone() };
}


// ---------- tecidos procedurais (canvas) ----------
const ESC_UV = 8;      // repetições da textura por metro
const TEX = 256;       // lado do ladrilho em pixels (todos os padrões têm período que divide 256 → sem emenda)
const suave = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const grampo = (x, a, b) => Math.min(b, Math.max(a, x));
const cacheTex = { h: {}, normal: {}, cor: {}, mat: {} };

const _ruidos = {};
function ruidoPeriodico(cel, semente) {
  const kk = cel + '_' + semente;
  if (_ruidos[kk]) return _ruidos[kk];
  let s = semente;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const g = new Float32Array(cel * cel).map(() => rnd());
  const out = new Float32Array(TEX * TEX), passo = TEX / cel;
  for (let y = 0; y < TEX; y++) for (let x = 0; x < TEX; x++) {
    const fx = x / passo, fy = y / passo, ix = Math.floor(fx), iy = Math.floor(fy);
    const tx = fx - ix, ty = fy - iy, sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
    const a = g[(iy % cel) * cel + (ix % cel)], b = g[(iy % cel) * cel + ((ix + 1) % cel)];
    const c = g[((iy + 1) % cel) * cel + (ix % cel)], d = g[((iy + 1) % cel) * cel + ((ix + 1) % cel)];
    out[y * TEX + x] = (a * (1 - sx) + b * sx) * (1 - sy) + (c * (1 - sx) + d * sx) * sy;
  }
  return (_ruidos[kk] = out);
}

// mapa de altura (0..1) e realce de cor por tipo de tecido
function alturaTecido(tipo) {
  if (cacheTex.h[tipo]) return cacheTex.h[tipo];
  const h = new Float32Array(TEX * TEX), tint = new Float32Array(TEX * TEX).fill(1);
  const gr = ruidoPeriodico(128, 11);
  const cume = (d) => 0.5 + 0.5 * Math.cos((d / 8) * Math.PI * 2);
  for (let y = 0; y < TEX; y++) for (let x = 0; x < TEX; x++) {
    const i = y * TEX + x;
    let v = 0.5;
    if (tipo === 'sarja') v = cume((x + y) % 8);
    else if (tipo === 'espinha') {
      const par = (x >> 4) & 1;
      v = cume(par ? (x + y) % 8 : (((x - y) % 8) + 8) % 8);
      if (x % 16 === 0) v *= 0.55;
    } else if (tipo === 'risca') {
      v = 0.35 + 0.5 * cume((x + y) % 8);
      if (x % 64 < 2) { v = 0.95; tint[i] = 1.55; }
    } else if (tipo === 'trama') {
      v = 0.5 + 0.45 * Math.cos((((x >> 2) + (y >> 2)) & 1 ? y : x) * Math.PI / 2);
    } else if (tipo === 'couro') {
      v = 0.65 * ruidoPeriodico(24, 5)[i] + 0.35 * gr[i];
    } else if (tipo === 'meia') {
      v = 0.5 + 0.4 * Math.cos(x * Math.PI / 2) * Math.cos(y * Math.PI / 2);
    } else if (tipo === 'malha') { // jérsei: colunas verticais com leve ondulação por fileira
      v = 0.5 + 0.34 * Math.cos(x * Math.PI / 2) + 0.12 * Math.sin(y * Math.PI / 4 + (x >> 1) * 1.57);
    } else if (tipo === 'canelado') { // ribana (punho, barra, gola)
      v = 0.5 + 0.5 * Math.cos(x * Math.PI / 4);
    } else if (tipo === 'jeans') { // sarja de brim com variação de lavagem
      v = 0.55 * cume((x + y) % 8) + 0.45 * ruidoPeriodico(64, 23)[i];
      tint[i] = 0.9 + 0.2 * ruidoPeriodico(8, 31)[i];
    } else if (tipo === 'poliester') { // nylon de jaqueta, bem liso
      v = 0.5 + 0.25 * cume((x + y) % 4 * 2);
    } else if (tipo === 'moletom') { // felpa macia
      v = 0.5 * ruidoPeriodico(64, 41)[i] + 0.5 * gr[i];
    }
    h[i] = v * 0.92 + gr[i] * 0.08; // grão leve
  }
  return (cacheTex.h[tipo] = { h, tint });
}
const CONTRASTE = { sarja: 0.2, espinha: 0.26, risca: 0.16, trama: 0.15, couro: 0.38, meia: 0.1, malha: 0.1, canelado: 0.45, jeans: 0.3, poliester: 0.06, moletom: 0.14 };
const FORCA_REL = { sarja: 2.2, espinha: 2.4, risca: 1.6, trama: 1.8, couro: 3.0, meia: 1.0, malha: 1.6, canelado: 2.6, jeans: 2.2, poliester: 0.6, moletom: 1.2 };

function texturaNormal(tipo) {
  if (cacheTex.normal[tipo]) return cacheTex.normal[tipo];
  const { h } = alturaTecido(tipo), f = FORCA_REL[tipo];
  const c = document.createElement('canvas'); c.width = c.height = TEX;
  const ctx = c.getContext('2d'), img = ctx.createImageData(TEX, TEX);
  const A = (x, y) => h[((y + TEX) % TEX) * TEX + ((x + TEX) % TEX)];
  for (let y = 0; y < TEX; y++) for (let x = 0; x < TEX; x++) {
    let nx = (A(x - 1, y) - A(x + 1, y)) * f, ny = (A(x, y - 1) - A(x, y + 1)) * f, nz = 1;
    const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l;
    const i = (y * TEX + x) * 4;
    img.data[i] = (nx * 0.5 + 0.5) * 255; img.data[i + 1] = (ny * 0.5 + 0.5) * 255; img.data[i + 2] = (nz * 0.5 + 0.5) * 255; img.data[i + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
  return (cacheTex.normal[tipo] = t);
}

function texturaCor(tipo, cor) {
  const k = tipo + cor;
  if (cacheTex.cor[k]) return cacheTex.cor[k];
  const { h, tint } = alturaTecido(tipo), base = new THREE.Color(cor).convertLinearToSRGB(), ct = CONTRASTE[tipo];
  const c = document.createElement('canvas'); c.width = c.height = TEX;
  const ctx = c.getContext('2d'), img = ctx.createImageData(TEX, TEX);
  for (let i = 0; i < TEX * TEX; i++) {
    const f = (1 + ct * (h[i] - 0.5)) * tint[i];
    img.data[i * 4] = grampo(base.r * f, 0, 1) * 255; img.data[i * 4 + 1] = grampo(base.g * f, 0, 1) * 255;
    img.data[i * 4 + 2] = grampo(base.b * f, 0, 1) * 255; img.data[i * 4 + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; t.colorSpace = THREE.SRGBColorSpace;
  return (cacheTex.cor[k] = t);
}

// material de tecido (um por tipo+cor, compartilhado entre os personagens)
function materialTecido(tipo, cor, { rough = 0.85, metal = 0, relevo = 0.9, lado = THREE.DoubleSide } = {}) {
  const k = [tipo, cor, rough, metal, relevo, lado].join('|');
  if (cacheTex.mat[k]) return cacheTex.mat[k];
  const m = new THREE.MeshStandardMaterial({ map: texturaCor(tipo, cor), normalMap: texturaNormal(tipo), normalScale: new THREE.Vector2(relevo, relevo),
    roughness: rough, metalness: metal, side: lado });
  return (cacheTex.mat[k] = m);
}
const matAcess = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.4, metalness: 0.25 });

// ---------- construção das roupas ----------
// Construtor de malha não indexada, com pesos de esqueleto herdados do vértice mais próximo do corpo.
class Malha {
  constructor(comCor = false) { this.p = []; this.n = []; this.u = []; this.si = []; this.sw = []; this.c = comCor ? [] : null; this.cor = new THREE.Color('#ffffff'); }
  vert(base, p, n, u, v, ref) {
    this.p.push(p[0], p[1], p[2]); this.n.push(n[0], n[1], n[2]); this.u.push(u, v);
    const i = ref >= 0 ? ref : maisPerto(base, p[0], p[1], p[2]);
    for (let k = 0; k < 4; k++) { this.si.push(base.skinI[i * 4 + k]); this.sw.push(base.skinW[i * 4 + k]); }
    if (this.c) this.c.push(this.cor.r, this.cor.g, this.cor.b);
  }
  // triângulo com mapeamento UV em caixa (eixo dominante da normal do triângulo)
  tri(base, a, b, c) {
    const e1 = [b.p[0] - a.p[0], b.p[1] - a.p[1], b.p[2] - a.p[2]], e2 = [c.p[0] - a.p[0], c.p[1] - a.p[1], c.p[2] - a.p[2]];
    const nx = Math.abs(e1[1] * e2[2] - e1[2] * e2[1]), ny = Math.abs(e1[2] * e2[0] - e1[0] * e2[2]), nz = Math.abs(e1[0] * e2[1] - e1[1] * e2[0]);
    const eixo = nx > ny && nx > nz ? 0 : (ny > nz ? 1 : 2);
    for (const q of [a, b, c]) {
      const [x, y, z] = q.p;
      const u = (eixo === 0 ? z : x) * ESC_UV, v = (eixo === 1 ? z : y) * ESC_UV;
      this.vert(base, q.p, q.n, u, v, q.i === undefined ? -1 : q.i);
    }
  }
  geo(base) {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2));
    g.setAttribute('skinIndex', new THREE.BufferAttribute(new Uint16Array(this.si), 4));
    g.setAttribute('skinWeight', new THREE.Float32BufferAttribute(this.sw, 4));
    if (this.c) g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    g.applyMatrix4(base.invCorpo); // volta ao espaço local do corpo (mesmo bindMatrix)
    return g;
  }
}

function maisPerto(base, x, y, z) {
  const P = base.posModelo; let melhor = 0, d0 = 1e9;
  for (let i = 0, n = base.n; i < n; i++) {
    const d = (P[i * 3] - x) ** 2 + (P[i * 3 + 1] - y) ** 2 + (P[i * 3 + 2] - z) ** 2;
    if (d < d0) { d0 = d; melhor = i; }
  }
  return melhor;
}

const _rc = new THREE.Raycaster();
// lança um raio contra o corpo em repouso; devolve ponto e normal suave da superfície
function acerta(base, o, d) {
  _rc.set(new THREE.Vector3(...o), new THREE.Vector3(...d));
  const h = _rc.intersectObject(base.malhaRepouso, false)[0];
  if (!h) return null;
  const P = base.posModelo, N = base.norModelo, f = h.face;
  const pa = new THREE.Vector3().fromArray(P, f.a * 3), pb = new THREE.Vector3().fromArray(P, f.b * 3), pc = new THREE.Vector3().fromArray(P, f.c * 3);
  const w = THREE.Triangle.getBarycoord(h.point, pa, pb, pc, new THREE.Vector3());
  const n = new THREE.Vector3();
  if (w) { n.fromArray(N, f.a * 3).multiplyScalar(w.x).addScaledVector(new THREE.Vector3().fromArray(N, f.b * 3), w.y).addScaledVector(new THREE.Vector3().fromArray(N, f.c * 3), w.z).normalize(); }
  else n.copy(f.normal);
  return { p: h.point.clone(), n };
}
const frenteEm = (base, x, y) => acerta(base, [x, y, 0.6], [0, 0, -1]);

// centro (z) do corpo numa altura, para lançar raios radiais de dentro para fora
function centroZ(base, y) {
  const P = base.posModelo; let s = 0, c = 0;
  for (let i = 0; i < base.n; i++) {
    if (Math.abs(P[i * 3 + 1] - y) < 0.01 && Math.abs(P[i * 3]) < 0.1 && Math.abs(P[i * 3 + 2]) < 0.15) { s += P[i * 3 + 2]; c++; }
  }
  return c ? s / c : 0;
}

// faixa que contorna o corpo numa altura (cinto, colarinho): de a0 a a1 (0 = frente, + para o lado esquerdo)
function anelEm(M, base, o) {
  const zc = centroZ(base, (o.y0 + o.y1) / 2), cols = [];
  for (let i = 0; i <= o.n; i++) {
    const a = o.a0 + (o.a1 - o.a0) * i / o.n, d = [Math.sin(a), 0, Math.cos(a)], col = [];
    for (const [r, y] of [[0, o.y0], [1, o.y1]]) {
      const h = acerta(base, [0, y, zc], d);
      if (!h) { col.push(null); continue; }
      const e = r ? o.e1 : o.e0;
      col.push({ p: [h.p.x + d[0] * e, y, h.p.z + d[2] * e], n: d, u: a * 0.055 * ESC_UV, v: y * ESC_UV, ref: [h.p.x, y, h.p.z] });
    }
    cols.push(col);
  }
  const mk = (q) => ({ p: q.p, n: q.n, i: -1, ref: q.ref });
  const v = (q) => M.vert(base, q.p, q.n, q.u, q.v, maisPerto(base, ...q.ref));
  for (let i = 0; i < o.n; i++) {
    const [a0, a1] = cols[i], [b0, b1] = cols[i + 1];
    if (!a0 || !a1 || !b0 || !b1) continue;
    for (const q of [a0, b0, b1, a0, b1, a1]) v(q);
  }
}

// casca: copia os triângulos selecionados do corpo, empurrando cada vértice ao longo da normal (e um extra opcional).
// `suav` = nº de passadas de suavização (alisa o tecido para não colar nos músculos do corpo; une vértices de costura).
// M pode ser uma lista de saídas; `tri` devolve 0/false (descarta), true/1 (1ª saída), 2 (2ª saída)...
// — a suavização é feita no conjunto todo, assim as emendas entre as partes (casaco/ribana) não abrem rachaduras.
function cascaEm(M, base, o) {
  const Ms = Array.isArray(M) ? M : [M];
  const P = base.posModelo, N = base.norModelo, I = base.indice, tris = [], dest = [], pos = new Map();
  for (let t = 0; t < I.length; t += 3) {
    const a = I[t], b = I[t + 1], c = I[t + 2];
    if (!o.vert(a) || !o.vert(b) || !o.vert(c)) continue;
    let r = o.tri ? o.tri(a, b, c) : 1;
    if (!r) continue;
    tris.push(a, b, c); dest.push(r === true ? 0 : r - 1);
  }
  for (const i of new Set(tris)) {
    const e = o.esp(i), x = o.extra ? o.extra(i) : null;
    pos.set(i, [P[i * 3] + N[i * 3] * e + (x ? x[0] : 0), P[i * 3 + 1] + N[i * 3 + 1] * e + (x ? x[1] : 0), P[i * 3 + 2] + N[i * 3 + 2] * e + (x ? x[2] : 0)]);
  }
  if (o.suav) {
    const chave = (i) => Math.round(P[i * 3] * 4000) + ',' + Math.round(P[i * 3 + 1] * 4000) + ',' + Math.round(P[i * 3 + 2] * 4000);
    const grupo = new Map(), viz = new Map(), cur = new Map();
    for (const i of pos.keys()) { const k = chave(i); if (!grupo.has(k)) { grupo.set(k, []); viz.set(k, new Set()); cur.set(k, pos.get(i).slice()); } grupo.get(k).push(i); }
    for (let t = 0; t < tris.length; t += 3) for (let u = 0; u < 3; u++) {
      const ka = chave(tris[t + u]), kb = chave(tris[t + (u + 1) % 3]);
      viz.get(ka).add(kb); viz.get(kb).add(ka);
    }
    for (let it = 0; it < o.suav; it++) {
      const nov = new Map();
      for (const [k, p] of cur) {
        const vs = viz.get(k); let x = 0, y = 0, z = 0;
        for (const kv of vs) { const q = cur.get(kv); x += q[0]; y += q[1]; z += q[2]; }
        const n = vs.size || 1;
        nov.set(k, [p[0] + (x / n - p[0]) * 0.5, p[1] + (y / n - p[1]) * 0.5, p[2] + (z / n - p[2]) * 0.5]);
      }
      for (const [k, p] of nov) cur.set(k, p);
    }
    for (const [k, ids] of grupo) for (const i of ids) { // a suavização nunca pode afundar o tecido no corpo
      const q = cur.get(k).slice(), e = o.esp(i) * 0.75;
      const d = (q[0] - P[i * 3]) * N[i * 3] + (q[1] - P[i * 3 + 1]) * N[i * 3 + 1] + (q[2] - P[i * 3 + 2]) * N[i * 3 + 2];
      if (d < e) { q[0] += N[i * 3] * (e - d); q[1] += N[i * 3 + 1] * (e - d); q[2] += N[i * 3 + 2] * (e - d); }
      pos.set(i, q);
    }
  }
  const vt = (i) => ({ p: pos.get(i), n: [N[i * 3], N[i * 3 + 1], N[i * 3 + 2]], i });
  for (let t = 0; t < tris.length; t += 3) Ms[dest[t / 3]].tri(base, vt(tris[t]), vt(tris[t + 1]), vt(tris[t + 2]));
}

// sólido simples (botão, bolso, fivela…) a partir de uma geometria do three, posto no espaço do modelo
function solidoEm(M, base, geo, matriz) {
  let g = geo.index ? geo.toNonIndexed() : geo.clone();
  g.applyMatrix4(matriz);
  const p = g.attributes.position, n = g.attributes.normal, v3 = [0, 1, 2].map(() => ({ p: [0, 0, 0], n: [0, 0, 0] }));
  for (let i = 0; i < p.count; i += 3) {
    for (let k = 0; k < 3; k++) { v3[k] = { p: [p.getX(i + k), p.getY(i + k), p.getZ(i + k)], n: [n.getX(i + k), n.getY(i + k), n.getZ(i + k)] }; }
    M.tri(base, v3[0], v3[1], v3[2]);
  }
}
// matriz que põe um objeto sobre a superfície: z local = normal, x local = lateral inclinada por `giro`
function matrizNaSuperficie(pt, offset, giro = 0, esc = [1, 1, 1], ref = [1, 0, 0]) {
  const z = pt.n.clone(), x = new THREE.Vector3(...ref);
  x.addScaledVector(z, -x.dot(z)).normalize();
  const y = new THREE.Vector3().crossVectors(z, x);
  x.applyAxisAngle(z, giro); y.applyAxisAngle(z, giro);
  const m = new THREE.Matrix4().makeBasis(x, y, z);
  m.setPosition(pt.p.clone().addScaledVector(z, offset));
  return m.multiply(new THREE.Matrix4().makeScale(...esc));
}

function casco(pts) { // envoltória convexa (Andrew) de pontos [x,z]
  const p = pts.slice().sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const cr = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const lo = [], up = [];
  for (const q of p) { while (lo.length >= 2 && cr(lo[lo.length - 2], lo[lo.length - 1], q) <= 0) lo.pop(); lo.push(q); }
  for (const q of p.slice().reverse()) { while (up.length >= 2 && cr(up[up.length - 2], up[up.length - 1], q) <= 0) up.pop(); up.push(q); }
  lo.pop(); up.pop();
  return lo.concat(up);
}

// ---------- peças de roupa (casual / streetwear) ----------
// Cada peça é uma casca do corpo (cascaEm) mais detalhes sólidos. Geometrias sem cor são cacheadas por corpo.
const CASACO = { // [masculino, feminino]
  zip:     { hem: [0.84, 0.88], eT: [0.0170, 0.0120], eA: [0.0155, 0.0110], aberto: 0.045, trim: 0.03, ribHem: 0.045, ribCuff: true, puff: 0.005 },
  bomber:  { hem: [0.93, 0.95], eT: [0.0205, 0.0150], eA: [0.0190, 0.0140], aberto: 0.040, trim: 0.03, ribHem: 0.06, ribCuff: true, puff: 0.008 },
  moletom: { hem: [0.86, 0.90], eT: [0.0165, 0.0120], eA: [0.0155, 0.0110], aberto: 0, ribHem: 0.05, ribCuff: true, puff: 0.005, canguru: true },
  cardiga: { hem: [0.80, 0.86], eT: [0.0135, 0.0100], eA: [0.0125, 0.0090], aberto: 0.055, trim: 0.045, ribHem: 0, ribCuff: true, puff: 0.002 },
  blazer:  { hem: [0.80, 0.88], eT: [0.0155, 0.0110], eA: [0.0125, 0.0095], aberto: 0, v: true, ribHem: 0, ribCuff: false, puff: 0, flare: [0.012, 0.005], flareY: 1.02 },
  // casaca longa (frock coat): aberta na frente, lapelas, aba até a coxa com fenda atrás, mangas que deixam o punho da camisa aparecer
  casaca:  { hem: [0.57, 0.60], eT: [0.0145, 0.0110], eA: [0.0105, 0.0090], aberto: 0.062, lapela: true, ribHem: 0, ribCuff: false, puff: 0, flare: [0.035, 0.03], flareY: 1.0, longa: true, fim: 0.94 },
};
const CALCA = { // ep = espessura [masc, fem]; bar = altura da barra (m)
  reta:    { ep: [0.0165, 0.0140], bar: 0.085, tecido: 'sarja', rough: 0.85 },
  jeans:   { ep: [0.0150, 0.0125], bar: 0.085, tecido: 'jeans', rough: 0.8, cinto: true },
  cargo:   { ep: [0.0215, 0.0185], bar: 0.085, tecido: 'sarja', rough: 0.9, bolsos: true },
  jogger:  { ep: [0.0200, 0.0170], bar: 0.085, tecido: 'moletom', rough: 0.95, punho: 0.165 },
  legging: { ep: [0.0036, 0.0036], bar: 0.07, tecido: 'malha', rough: 0.6 },
  short:   { ep: [0.0170, 0.0150], bar: 0.085, tecido: 'sarja', rough: 0.9, curto: true },
  saia:    { ep: [0.0075, 0.0075], bar: 0.085, tecido: 'jeans', rough: 0.85, saia: true },
  vestido: { ep: [0.0075, 0.0075], bar: 0.085, tecido: 'moletom', rough: 0.9, saia: true, babado: true },
};
const escurece = (hex, f) => '#' + new THREE.Color(hex).multiplyScalar(f).getHexString();
const peca = (base, chave, fn) => (base.geoCache[chave] = base.geoCache[chave] || fn());

function medidas(base) {
  if (base.med) return base.med;
  const rp = base.restPos, masc = base.sexo === 'm';
  return (base.med = { masc, g: masc ? 0 : 1, rp, P: base.posModelo, N: base.norModelo, TA: base.tAnte, TB: base.tBraco,
    W: (i, k) => base.pesos[i * N_GRUPOS + k], yN: rp.neck_01.y, yTopo: rp.neck_01.y - 0.02, yCos: 1.045 });
}

// camiseta: tronco + manga curta; "dentro" = enfiada na calça (aparece o cinto)
function pecaCamiseta(base, dentro) {
  return peca(base, 'tee' + (dentro ? 'D' : ''), () => {
    const { P, W, TB, yN } = medidas(base), M = new Malha(), hem = dentro ? 0.96 : 0.88;
    cascaEm(M, base, {
      suav: 2,
      vert: (i) => W(i, 0) >= 0.5 || (W(i, 1) >= 0.5 && TB[i] < 0.5) || (W(i, 3) + W(i, 4) >= 0.5 && P[i * 3 + 1] > hem && P[i * 3 + 1] < 1.1),
      esp: (i) => { const y = P[i * 3 + 1]; return (W(i, 1) >= 0.5 ? 0.0068 : 0.0055) + (dentro ? 0 : 0.0085 * suave(1.14, 1.02, y)); },
    });
    anelEm(M, base, { y0: yN - 0.03, y1: yN + 0.004, e0: 0.0075, e1: 0.012, a0: 0, a1: Math.PI * 2, n: 30 }); // gola
    return M.geo(base);
  });
}

// capuz caído: gola enrolada em volta do pescoço + bolsa nas costas
function capuzEm(M, base, esp) {
  const { yN } = medidas(base), zc = centroZ(base, yN);
  anelEm(M, base, { y0: yN - 0.045, y1: yN + 0.012, e0: esp + 0.012, e1: esp + 0.02, a0: 0.55, a1: Math.PI * 2 - 0.55, n: 30 });
  solidoEm(M, base, new THREE.SphereGeometry(1, 18, 12), new THREE.Matrix4().compose(new THREE.Vector3(0, yN - 0.014, zc - 0.075),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(0.35, 0, 0)), new THREE.Vector3(0.1, 0.068, 0.07)));
}
function pecaCapuz(base) {
  return peca(base, 'capuz', () => { const M = new Malha(); capuzEm(M, base, 0.016); return M.geo(base); });
}

// casaco (jaqueta zíper, bomber, moletom, cardigã, blazer): { main, rib, acess }
function pecaCasaco(base, tipo, capuz, relogio) {
  return peca(base, `casaco_${tipo}_${capuz ? 1 : 0}_${relogio ? 1 : 0}`, () => {
    const { P, N, W, TA, yN, yTopo, masc, g } = medidas(base), C = CASACO[tipo];
    const hem = C.hem[g], eT = C.eT[g], eA = C.eA[g], fim = relogio ? 0.82 : (C.fim || 0.975), cuffI = fim - 0.11;
    const yV = masc ? 1.22 : 1.25;
    const gap = (y) => C.aberto * (1 + 0.6 * suave(1.05, 1.45, y));
    const metade = (y) => 0.02 + (y - yV) * 0.24;
    const yL0 = C.v ? yV : 1.02;
    const larguraL = (y) => 0.03 + 0.04 * Math.sin(Math.PI * grampo((y - yL0) / (yTopo - yL0), 0, 1));
    const vert = (i) => {
      const tr = W(i, 0), ua = W(i, 1), fa = W(i, 2), pl = W(i, 3), th = W(i, 4);
      if (tr + ua + fa >= 0.5) return !(fa >= 0.5 && TA[i] > fim);
      return pl + th >= 0.5 && P[i * 3 + 1] > hem;
    };
    const esp = (i) => {
      const tr = W(i, 0) + W(i, 3) + W(i, 4), br = W(i, 1) + W(i, 2), y = P[i * 3 + 1], fa = W(i, 2) >= 0.3;
      let e = (tr * eT + br * eA) / ((tr + br) || 1);
      if (fa) e += C.puff * suave(0.3, 0.8, TA[i]);
      if (fa && C.ribCuff) e *= 1 - 0.38 * suave(cuffI - 0.05, cuffI + 0.02, TA[i]);       // punho justo
      if (C.ribHem && br < 0.5) e *= 0.62 + 0.38 * suave(hem + C.ribHem - 0.01, hem + C.ribHem + 0.04, y); // barra justa (efeito bolsa)
      if ((C.v || C.lapela) && N[i * 3 + 2] > 0 && y > yL0 - 0.02 && y < yTopo + 0.02) { // lapela em relevo
        const d = Math.abs(P[i * 3]) - (C.v ? metade(y) : gap(y)), w = larguraL(y);
        if (d > -0.01 && d < w) e += 0.011 * (1 - suave(w * 0.55, w, d));
      }
      return e;
    };
    const parte = (a, b, c) => {
      const cx = (P[a * 3] + P[b * 3] + P[c * 3]) / 3, cy = (P[a * 3 + 1] + P[b * 3 + 1] + P[c * 3 + 1]) / 3, nz = (N[a * 3 + 2] + N[b * 3 + 2] + N[c * 3 + 2]) / 3;
      const ta = (TA[a] + TA[b] + TA[c]) / 3, fa = W(a, 2) >= 0.5 && W(b, 2) >= 0.5 && W(c, 2) >= 0.5, braco = W(a, 1) + W(a, 2) >= 0.5;
      if (nz > 0.1 && cy < yTopo + 0.03) {
        if (C.aberto && Math.abs(cx) < gap(cy)) return null;                 // casaco aberto: aparece a camiseta
        if (C.v && cy > yV - 0.01 && Math.abs(cx) < metade(cy) + 0.004) return null; // abertura em V do blazer
      }
      if (C.longa) { // casaca: sem tecido entre as pernas e fenda atrás
        const nx = (N[a * 3] + N[b * 3] + N[c * 3]) / 3;
        if (cy < 0.95 && nx * Math.sign(cx || 1) < -0.35) return null;
        if (cy < 1.04 && nz < -0.1 && Math.abs(cx) < 0.035 + 0.04 * suave(1.0, hem, cy)) return null;
      }
      if (fa && C.ribCuff && ta > cuffI) return 'rib';
      if (C.ribHem && !braco && cy < hem + C.ribHem) return 'rib';
      if (C.trim && nz > 0.1 && Math.abs(cx) < gap(cy) + C.trim) return 'rib';
      return 'main';
    };
    const Mm = new Malha(), Mr = new Malha(), MA = new Malha(true);
    cascaEm([Mm, Mr], base, { suav: 3, vert, esp, tri: (a, b, c) => { const r = parte(a, b, c); return r === 'main' ? 1 : (r === 'rib' ? 2 : 0); }, extra: (i) => { // barra alargada (blazer, casaca)
      if (!C.flare) return null; const y = P[i * 3 + 1], f = C.flare[g] * suave(C.flareY, hem + 0.02, y), h = Math.hypot(N[i * 3], N[i * 3 + 2]) || 1;
      return f ? [N[i * 3] / h * f, 0, N[i * 3 + 2] / h * f] : null; } });
    const jEsp = (pt) => esp(maisPerto(base, pt.p.x, pt.p.y, pt.p.z));
    // gola
    if (tipo === 'moletom') anelEm(Mr, base, { y0: yN - 0.035, y1: yN + 0.012, e0: 0.0165, e1: 0.0155, a0: 0, a1: Math.PI * 2, n: 30 });
    else if (tipo === 'bomber') anelEm(Mr, base, { y0: yN - 0.04, y1: yN + 0.02, e0: 0.02, e1: 0.019, a0: 0.55, a1: Math.PI * 2 - 0.55, n: 28 });
    else if (tipo === 'blazer' || tipo === 'casaca') anelEm(Mm, base, { y0: yN - 0.04, y1: yN + 0.012, e0: 0.026, e1: 0.034, a0: 0.9, a1: Math.PI * 2 - 0.9, n: 28 });
    if (capuz) capuzEm(Mm, base, eT);
    if (tipo === 'casaca') { // cinto fino vinho nas costas, na cintura, com fivela
      MA.cor.set('#6b1f2a');
      anelEm(MA, base, { y0: 1.07, y1: 1.1, e0: eT + 0.004, e1: eT + 0.004, a0: Math.PI - 1.05, a1: Math.PI + 1.05, n: 22 });
      const pt = acerta(base, [0, 1.085, -0.6], [0, 0, 1]);
      if (pt) { MA.cor.set('#b08d3c'); solidoEm(MA, base, new THREE.BoxGeometry(0.03, 0.026, 0.005), matrizNaSuperficie(pt, eT + 0.007)); }
    }
    if (tipo === 'blazer') { // bolso de peito, bolsos de aba e botões
      const pb = frenteEm(base, 0.095, masc ? 1.31 : 1.33);
      if (pb) solidoEm(Mm, base, new THREE.BoxGeometry(0.1, 0.013, 0.005), matrizNaSuperficie(pb, jEsp(pb) + 0.0015, -0.12));
      if (masc) for (const sx of [-1, 1]) { const p2 = frenteEm(base, sx * 0.125, 0.93); if (p2) solidoEm(Mm, base, new THREE.BoxGeometry(0.15, 0.04, 0.006), matrizNaSuperficie(p2, jEsp(p2) + 0.0025, sx * 0.05)); }
      MA.cor.set('#101012');
      for (const y of [yV - 0.012, yV - 0.095, yV - 0.178]) { const pt = frenteEm(base, 0, y); if (pt) solidoEm(MA, base, new THREE.CylinderGeometry(0.0085, 0.0085, 0.004, 14).rotateX(Math.PI / 2), matrizNaSuperficie(pt, jEsp(pt) + 0.002)); }
    }
    if (tipo === 'zip' || tipo === 'bomber') { // zíper nas duas bordas
      MA.cor.set('#aeb3ba');
      for (const sx of [-1, 1]) for (let y = yTopo; y > hem + (C.ribHem || 0) - 0.01; y -= 0.03) {
        const pt = frenteEm(base, sx * (gap(y) + 0.003), y);
        if (pt) solidoEm(MA, base, new THREE.BoxGeometry(0.007, 0.017, 0.0035), matrizNaSuperficie(pt, jEsp(pt) + 0.0012));
      }
    }
    if (tipo === 'cardiga') { // botões na tira da frente
      MA.cor.set('#2a2622');
      for (const y of [1.30, 1.20, 1.10, 1.0]) { const pt = frenteEm(base, gap(y) + C.trim * 0.5, y); if (pt) solidoEm(MA, base, new THREE.CylinderGeometry(0.0075, 0.0075, 0.004, 12).rotateX(Math.PI / 2), matrizNaSuperficie(pt, jEsp(pt) + 0.002)); }
    }
    if (tipo === 'moletom') { // bolso canguru + bocas do bolso
      const pt = frenteEm(base, 0, hem + 0.17);
      if (pt) {
        solidoEm(Mm, base, new THREE.BoxGeometry(0.23, 0.11, 0.006), matrizNaSuperficie(pt, jEsp(pt) + 0.002));
        MA.cor.set('#26262a');
        for (const sx of [-1, 1]) solidoEm(MA, base, new THREE.BoxGeometry(0.005, 0.085, 0.002), matrizNaSuperficie(pt, jEsp(pt) + 0.0052).multiply(new THREE.Matrix4().makeTranslation(sx * 0.1, 0, 0)).multiply(new THREE.Matrix4().makeRotationZ(sx * -0.55)));
      }
    }
    if (capuz) { // cordões do capuz
      MA.cor.set('#e8e6e0');
      for (const sx of [-1, 1]) {
        const pt = frenteEm(base, sx * (C.aberto ? gap(yN - 0.1) + 0.012 : 0.04), yN - 0.13);
        if (pt) { const m = matrizNaSuperficie(pt, jEsp(pt) + 0.004); solidoEm(MA, base, new THREE.CylinderGeometry(0.0025, 0.0025, 0.15, 6), m);
          solidoEm(MA, base, new THREE.CylinderGeometry(0.0045, 0.0045, 0.014, 8), m.clone().multiply(new THREE.Matrix4().makeTranslation(0, -0.082, 0))); }
      }
    }
    return { main: Mm.geo(base), rib: Mr.p.length ? Mr.geo(base) : null, acess: MA.p.length ? MA.geo(base) : null };
  });
}

// calça / short / saia (+ punho canelado do jogger): { main, rib, acess(bolsos cargo) }
function pecaCalca(base, tipo) {
  return peca(base, 'calca_' + tipo, () => {
    const { P, W, rp, masc, g, yCos } = medidas(base), C = CALCA[tipo], ep = C.ep[g], punho = C.punho || 0;
    const yBarraSaia = rp.calf_l.y + (C.babado ? 0.09 : 0.03), yCurto = rp.calf_l.y + 0.06;
    const Mm = new Malha(), Mr = new Malha(), MA = new Malha(true);
    const vert = (i) => {
      const y = P[i * 3 + 1];
      if (W(i, 6) >= 0.4 || W(i, 7) >= 0.5) return false;
      if (C.saia) return y > yBarraSaia && y < yCos && W(i, 5) < 0.4 && W(i, 0) + W(i, 3) + W(i, 4) >= 0.5;
      if (C.curto && y < yCurto) return false;
      if (W(i, 5) >= 0.5 && y < C.bar) return false;
      return W(i, 4) + W(i, 5) >= 0.5 || (W(i, 0) + W(i, 3) >= 0.5 && y < yCos);
    };
    const esp = (i) => {
      const y = P[i * 3 + 1];
      if (C.saia) return 0.0075 + 0.0105 * suave(1.03, 0.94, y) - 0.0045 * suave(0.72, yBarraSaia, y) + (C.babado ? 0.012 * (1 - suave(yBarraSaia + 0.02, yBarraSaia + 0.08, y)) : 0);
      let e = ep + (C.tecido === 'malha' ? 0 : 0.005 * W(i, 5)); // panturrilha um pouco mais folgada (calça reta)
      if (punho) { e += 0.006 * suave(0.18, 0.32, y); e *= 0.62 + 0.38 * suave(punho, punho + 0.05, y); }
      if (C.curto) e += 0.006 * (1 - suave(yCurto + 0.03, yCurto + 0.045, y));   // barra dobrada
      return e;
    };
    cascaEm([Mm, Mr], base, { suav: 3, vert, esp, tri: punho ? (a, b, c) => ((P[a * 3 + 1] + P[b * 3 + 1] + P[c * 3 + 1]) / 3 >= punho ? 1 : 2) : null });
    if (C.bolsos) for (const sx of [-1, 1]) { // bolsos cargo na lateral da coxa
      const pt = acerta(base, [sx * 0.7, 0.70, rp.thigh_l.z], [-sx, 0, 0]);
      if (!pt) continue;
      const m = matrizNaSuperficie(pt, ep + 0.0165, 0, [1, 1, 1], [0, 0, 1]);
      solidoEm(Mm, base, new THREE.BoxGeometry(0.125, 0.15, 0.034), m);
      solidoEm(Mm, base, new THREE.BoxGeometry(0.127, 0.045, 0.039), m.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0.058, 0)));
    }
    return { main: Mm.geo(base), rib: Mr.p.length ? Mr.geo(base) : null, acess: MA.p.length ? MA.geo(base) : null, ep };
  });
}
// cinto de couro (jeans/reta) + fivela
function pecaCinto(base) {
  return peca(base, 'cinto', () => { const M = new Malha(); anelEm(M, base, { y0: 1.012, y1: 1.054, e0: 0.0125, e1: 0.0125, a0: 0, a1: Math.PI * 2, n: 44 }); return M.geo(base); });
}
// meia-calça / meia 3/4
function pecaMeia(base, tipo) {
  return peca(base, 'meia_' + tipo, () => {
    const { P, W, rp } = medidas(base), M = new Malha();
    if (tipo === 'meia3') cascaEm(M, base, { vert: (i) => W(i, 5) >= 0.5 && P[i * 3 + 1] > 0.065 && P[i * 3 + 1] < rp.calf_l.y - 0.1, esp: () => 0.0042 });
    else cascaEm(M, base, { vert: (i) => (W(i, 5) >= 0.5 || (W(i, 4) >= 0.5 && P[i * 3 + 1] < 0.7)) && P[i * 3 + 1] > 0.065 && W(i, 6) < 0.4, esp: () => 0.0035 });
    return M.geo(base);
  });
}

// ---------- calçados ----------
const SAPATO = { social: { alto: 0.12, sola: 0.016, rough: 0.35 }, tenis: { alto: 0.115, sola: 0.028, rough: 0.7 }, tenisAlto: { alto: 0.15, sola: 0.03, rough: 0.7 }, bota: { alto: 0.34, sola: 0.02, rough: 0.55, salto: 0.03 } };
function dadosPe(base) {
  if (base.pes) return base.pes;
  const { P, W } = medidas(base), pes = {};
  for (const sx of [1, -1]) {
    const pts = []; let yMin = 9, zMin = 9, zMax = -9, cx = 0, cn = 0;
    for (let i = 0; i < base.n; i++) {
      if (W(i, 6) < 0.5 || P[i * 3] * sx <= 0) continue;
      yMin = Math.min(yMin, P[i * 3 + 1]); zMin = Math.min(zMin, P[i * 3 + 2]); zMax = Math.max(zMax, P[i * 3 + 2]);
      if (P[i * 3 + 1] < 0.045) pts.push([P[i * 3], P[i * 3 + 2]]);
      cx += P[i * 3]; cn++;
    }
    const hull = casco(pts);
    pes[sx] = { hull, yMin, zMin, zMax, cx: cx / cn, hx: hull.reduce((s, q) => s + q[0], 0) / hull.length, hz: hull.reduce((s, q) => s + q[1], 0) / hull.length };
  }
  return (base.pes = pes);
}
function pecaSapato(base, tipo) {
  return peca(base, 'sapato_' + tipo, () => {
    const { P, W } = medidas(base), S = SAPATO[tipo], M = new Malha();
    cascaEm(M, base, { vert: (i) => W(i, 6) >= 0.5 || (W(i, 5) >= 0.5 && P[i * 3 + 1] < S.alto), esp: (i) => 0.0075 + (tipo === 'bota' ? 0.006 * suave(0.2, 0.34, P[i * 3 + 1]) : 0) });
    return M.geo(base);
  });
}
// partes coloridas do calçado (sola, bico, calcanhar, cadarços) em vertex colors
function acessoriosSapato(MA, base, sap) {
  const { P, W } = medidas(base), S = SAPATO[sap.tipo], pes = dadosPe(base);
  for (const sx of [1, -1]) {
    const f = pes[sx], L = f.zMax - f.zMin;
    MA.cor.set(sap.sola || '#f2efe8');
    const sh = new THREE.Shape();
    f.hull.forEach((q, k) => { const x = f.hx + (q[0] - f.hx) * 1.14, z = f.hz + (q[1] - f.hz) * 1.07; k ? sh.lineTo(x, z) : sh.moveTo(x, z); });
    const g = new THREE.ExtrudeGeometry(sh, { depth: S.sola, bevelEnabled: false }).rotateX(Math.PI / 2).translate(0, f.yMin + S.sola, 0);
    solidoEm(MA, base, g, new THREE.Matrix4());
    if (S.salto) { MA.cor.set(escurece(sap.sola || '#3a2a1e', 0.8)); solidoEm(MA, base, new THREE.BoxGeometry(0.056, S.salto, 0.06), new THREE.Matrix4().makeTranslation(f.hx, f.yMin + S.salto / 2, f.zMin + 0.035)); }
    MA.cor.set(sap.detalhe || sap.sola || '#f2efe8');
    if (sap.tipo !== 'bota' && sap.tipo !== 'social') { // bico e calcanhar em cor de destaque
      cascaEm(MA, base, { vert: (i) => W(i, 6) >= 0.5 && P[i * 3 + 2] * 1 > f.zMin + 0.6 * L && P[i * 3] * sx > 0 && P[i * 3 + 1] > 0.03, esp: () => 0.0098 });
      cascaEm(MA, base, { vert: (i) => (W(i, 6) >= 0.5 || W(i, 5) >= 0.5) && P[i * 3 + 2] < f.zMin + 0.3 * L && P[i * 3] * sx > 0 && P[i * 3 + 1] > 0.035 && P[i * 3 + 1] < S.alto, esp: () => 0.0098 });
      MA.cor.set(sap.cadarco || '#f5f5f3');
      for (const fr of [0.6, 0.69, 0.78, 0.87]) {
        const pt = acerta(base, [f.cx, 0.2, f.zMin + fr * L], [0, -1, 0]);
        if (pt && pt.p.y > 0.03 && pt.p.y < 0.115) solidoEm(MA, base, new THREE.BoxGeometry(0.046, 0.0035, 0.009), matrizNaSuperficie(pt, 0.0105));
      }
    }
  }
}

// ---------- acessórios que andam com o corpo (corrente, relógio, alça de mochila) ----------
function acessoriosCorpo(MA, base, ac, jaqueta) {
  const { yN, rp } = medidas(base);
  if (ac.corrente) { // corrente fina com pingente
    MA.cor.set('#c9ccd2');
    const pts = [], zc = centroZ(base, yN - 0.02);
    for (const [x, y] of [[0, yN - 0.2], [0.03, yN - 0.15], [0.05, yN - 0.085], [0.062, yN - 0.03]]) { const h = frenteEm(base, x, y); if (h) pts.push(new THREE.Vector3(h.p.x + h.n.x * 0.0105, h.p.y + h.n.y * 0.0105, h.p.z + h.n.z * 0.0105)); }
    const dir = pts.slice(1).map((q) => new THREE.Vector3(-q.x, q.y, q.z));
    const volta = [0.5, 0.8, 1, 1.2, 1.5].map((f) => { const a = Math.PI * f, d = [Math.sin(a), 0, Math.cos(a)], h = acerta(base, [0, yN - 0.02, zc], d); return h ? new THREE.Vector3(h.p.x + d[0] * 0.012, yN - 0.02, h.p.z + d[2] * 0.012) : null; }).filter(Boolean);
    // pingente → lado esquerdo (de baixo para cima) → pescoço (esq→costas→dir) → lado direito (de cima para baixo)
    const ordem = [pts[0], ...pts.slice(1), ...volta, ...dir.slice().reverse()];
    solidoEm(MA, base, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(ordem, true), 60, 0.0018, 5, true), new THREE.Matrix4());
    solidoEm(MA, base, new THREE.BoxGeometry(0.014, 0.022, 0.004), matrizNaSuperficie({ p: pts[0].clone(), n: new THREE.Vector3(0, 0, 1) }, 0.004));
  }
  if (ac.relogio) { // relógio no pulso esquerdo
    const e = rp.lowerarm_l, m = rp.hand_l, tw = 0.88, x = e.x + (m.x - e.x) * tw;
    MA.cor.set('#18181c');
    const { W, TA } = medidas(base);
    cascaEm(MA, base, { vert: (i) => W(i, 2) >= 0.5 && base.posModelo[i * 3] > 0 && TA[i] > 0.84 && TA[i] < 0.93, esp: () => 0.0105 });
    const pt = acerta(base, [x, 2, e.z], [0, -1, 0]);
    if (pt) { solidoEm(MA, base, new THREE.BoxGeometry(0.038, 0.0085, 0.038), matrizNaSuperficie(pt, 0.0105 + 0.004)); MA.cor.set('#3a4452'); solidoEm(MA, base, new THREE.BoxGeometry(0.03, 0.002, 0.03), matrizNaSuperficie(pt, 0.0105 + 0.0085)); }
  }
  if (ac.mochila) { // alça de mochila sobre o ombro direito, descendo pelo peito
    MA.cor.set(ac.mochila);
    const caminho = [[-0.07, yN - 0.005], [-0.085, yN - 0.07], [-0.1, yN - 0.17], [-0.11, yN - 0.27], [-0.118, yN - 0.38]];
    const grade = [];
    for (let k = 0; k < caminho.length - 1; k++) for (let s = 0; s < 4; s++) {
      const t = s / 4, x = caminho[k][0] + (caminho[k + 1][0] - caminho[k][0]) * t, y = caminho[k][1] + (caminho[k + 1][1] - caminho[k][1]) * t;
      const linha = [];
      for (const c of [-1, 0, 1]) { const h = frenteEm(base, x + c * 0.019, y); linha.push(h ? { p: [h.p.x + h.n.x * jaqueta, h.p.y + h.n.y * jaqueta, h.p.z + h.n.z * jaqueta], n: [h.n.x, h.n.y, h.n.z] } : null); }
      grade.push(linha);
    }
    for (let r = 0; r < grade.length - 1; r++) for (let c = 0; c < 2; c++) {
      const a = grade[r][c], b = grade[r][c + 1], d = grade[r + 1][c], e = grade[r + 1][c + 1];
      if (a && b && d && e) { MA.tri(base, a, b, e); MA.tri(base, a, e, d); }
    }
  }
}

// ---------- acessórios de cabeça: presos ao osso Head (boné, beanie, óculos, fone) ----------
function acessoriosCabeca(cena, base, ac, cabeca) {
  const { cab } = base, ell = new THREE.Vector3(cab.rx, cab.ry, cab.rz), c0 = new THREE.Vector3(0, cab.cy, cab.cz);
  const pecas = [];
  const mat = (m, g) => { g.userData = { mat: m }; pecas.push(g); };
  const aplica = (g, t, q, s) => g.applyMatrix4(new THREE.Matrix4().compose(t, q || new THREE.Quaternion(), s || new THREE.Vector3(1, 1, 1)));
  const escUV = (g, k) => { const uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * k, uv.getY(i) * k); return g; };
  const juntar = (gs) => mergeGeometries(gs.map((g) => { const x = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(x.attributes)) if (!['position', 'normal', 'uv'].includes(k)) x.deleteAttribute(k); return x; }));
  const dom = (tm, extra, cor, tecido) => { // calota (cap/beanie)
    const e = ell.clone().addScalar(extra);
    const cal = new THREE.SphereGeometry(1, 30, 16, 0, Math.PI * 2, 0, tm);
    aplica(cal, c0, null, e);
    return cal;
  };
  if (ac.beanie) { // gorro fino com dobra
    const yCorte = 0.034, th = Math.acos(yCorte / (cab.ry + 0.018));
    const cal = dom(th, 0.018);
    const dobra = new THREE.TorusGeometry(1, 0.075, 10, 40).rotateX(Math.PI / 2);
    const rr = Math.sin(th);
    aplica(dobra, new THREE.Vector3(0, cab.cy + yCorte, cab.cz), null, new THREE.Vector3((cab.rx + 0.018) * rr * 1.0, (cab.rx + 0.018) * 0.9, (cab.rz + 0.018) * rr * 1.0));
    mat(materialTecido('malha', ac.beanie, { rough: 0.95 }), escUV(juntar([cal, dobra]), 5));
  }
  if (ac.bone) { // boné com aba
    const yCorte = 0.065, th = Math.acos(yCorte / (cab.ry + 0.016));
    const cal = dom(th, 0.016);
    const aba = new THREE.CylinderGeometry(1, 1, 0.005, 24, 1, false, -1.0, 2.0).rotateX(0.07);
    aplica(aba, new THREE.Vector3(0, cab.cy + yCorte + 0.006, cab.cz + 0.01), null, new THREE.Vector3(cab.rx * 1.1, 1, cab.rz * 1.4));
    mat(materialTecido('sarja', ac.bone, { rough: 0.9 }), escUV(juntar([cal, aba]), 5));
  }
  if (ac.oculos) {
    const grau = ac.oculos === 'grau', cor = ac.corArmacao || (grau ? '#1c1c20' : '#16161a');
    const ye = base.centroOlhos.y, zf = Math.max(frenteEm(base, 0.031, ye)?.p.z ?? 0, base.frenteOlhos.z) + 0.011;
    const gs = [], lentes = [];
    for (const sx of [-1, 1]) {
      const t = new THREE.TorusGeometry(0.0185, 0.0016, 8, 28); aplica(t, new THREE.Vector3(sx * 0.0315, ye, zf), null, new THREE.Vector3(1.08, 0.94, 1)); gs.push(t);
      const l = new THREE.CircleGeometry(0.0185, 24); aplica(l, new THREE.Vector3(sx * 0.0315, ye, zf), null, new THREE.Vector3(1.08, 0.94, 1)); lentes.push(l);
      const a = new THREE.Vector3(sx * 0.052, ye + 0.002, zf), b = new THREE.Vector3(sx * (cab.rx - 0.004), ye + 0.004, cab.cz + 0.02);
      const len = a.distanceTo(b), br = new THREE.BoxGeometry(0.003, 0.004, len);
      aplica(br, a.clone().add(b).multiplyScalar(0.5), new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 0, 1), b.clone().sub(a).normalize())); gs.push(br);
    }
    const ponte = new THREE.BoxGeometry(0.014, 0.003, 0.003); aplica(ponte, new THREE.Vector3(0, ye + 0.006, zf - 0.001)); gs.push(ponte);
    mat(new THREE.MeshStandardMaterial({ color: cor, roughness: 0.35, metalness: 0.2 }), juntar(gs));
    mat(grau ? new THREE.MeshStandardMaterial({ color: '#dfeaf2', roughness: 0.05, metalness: 0, transparent: true, opacity: 0.14, depthWrite: false })
      : new THREE.MeshStandardMaterial({ color: ac.corLente || '#2a2430', roughness: 0.12, metalness: 0.45, transparent: true, opacity: 0.93 }), juntar(lentes));
  }
  if (ac.fone) { // fone grande sobre a cabeça
    const xc = cab.rx + (ac.beanie ? 0.05 : 0.036), top = cab.cy + cab.ry + (ac.beanie || ac.bone ? 0.024 : 0.012), yc = cab.cy - 0.01, zc = cab.cz - 0.012;
    const arco = new THREE.TorusGeometry(1, 0.05, 8, 40, Math.PI);
    aplica(arco, new THREE.Vector3(0, yc, zc), null, new THREE.Vector3(xc, top - yc, 0.12));
    const gs = [arco];
    for (const sx of [-1, 1]) {
      const copo = new THREE.CylinderGeometry(0.043, 0.043, 0.03, 24).rotateZ(Math.PI / 2); aplica(copo, new THREE.Vector3(sx * (xc + 0.004), yc, zc)); gs.push(copo);
      const almo = new THREE.CylinderGeometry(0.037, 0.037, 0.012, 20).rotateZ(Math.PI / 2); aplica(almo, new THREE.Vector3(sx * (xc - 0.017), yc, zc)); gs.push(almo);
    }
    mat(new THREE.MeshStandardMaterial({ color: ac.fone, roughness: 0.45, metalness: 0.25 }), juntar(gs));
  }
  for (const g of pecas) {
    const m = new THREE.Mesh(g, g.userData.mat);
    m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false;
    cena.add(m);
  }
  cena.updateMatrixWorld(true);
  cena.children.filter((o) => o.isMesh && pecas.includes(o.geometry)).forEach((m) => cabeca.attach(m));
}

function materialPele(base, v) {
  const m = new THREE.MeshStandardMaterial({ map: base.texPele, roughness: 0.62 });
  const alvo = new THREE.Color(v.pele);
  m.color = new THREE.Color(Math.min(1.25, alvo.r / PELE_BASE.r), Math.min(1.25, alvo.g / PELE_BASE.g), Math.min(1.25, alvo.b / PELE_BASE.b));
  return m;
}

// camisa social: tronco + mangas longas (punho branco aparece além da manga do casaco) + gola alta
function pecaCamisa(base) {
  return peca(base, 'camisa', () => {
    const { P, W, TA, yN } = medidas(base), M = new Malha();
    cascaEm(M, base, {
      suav: 2,
      vert: (i) => { const tr = W(i, 0), ua = W(i, 1), fa = W(i, 2), pl = W(i, 3), y = P[i * 3 + 1];
        if (tr + ua + fa >= 0.5) return !(fa >= 0.5 && TA[i] > 0.985);
        return pl >= 0.5 && y > 0.95 && y < 1.06; },
      esp: (i) => (W(i, 1) + W(i, 2) >= 0.5 ? 0.0075 : 0.0055),
    });
    cascaEm(M, base, { vert: (i) => W(i, 2) >= 0.5 && TA[i] > 0.8 && TA[i] < 0.985, esp: () => 0.0125 }); // punhos
    anelEm(M, base, { y0: yN - 0.012, y1: yN + 0.055, e0: 0.014, e1: 0.022, a0: 0.18, a1: Math.PI * 2 - 0.18, n: 32 }); // gola alta
    return M.geo(base);
  });
}
// colete abotoado (aparece na abertura da casaca)
function pecaColete(base) {
  return peca(base, 'colete', () => {
    const { P, W, yTopo } = medidas(base), M = new Malha();
    cascaEm(M, base, { suav: 2, vert: (i) => W(i, 0) + W(i, 3) >= 0.5 && W(i, 1) < 0.3 && P[i * 3 + 1] > 0.99 && P[i * 3 + 1] < yTopo - 0.03, esp: () => 0.0105 });
    return M.geo(base);
  });
}
// laço (gravata borboleta) e botões do colete, em vertex colors
function lacoEColete(MA, base, v) {
  const { yN, yTopo } = medidas(base);
  if (v.laco) {
    MA.cor.set(v.laco);
    const pt = frenteEm(base, 0, yN + 0.022);
    if (pt) {
      const m = matrizNaSuperficie(pt, 0.026);
      solidoEm(MA, base, new THREE.SphereGeometry(1, 12, 8), m.clone().multiply(new THREE.Matrix4().makeScale(0.0095, 0.0085, 0.0075)));
      for (const sx of [-1, 1]) solidoEm(MA, base, new THREE.SphereGeometry(1, 12, 8), m.clone().multiply(new THREE.Matrix4().makeTranslation(sx * 0.024, 0, 0)).multiply(new THREE.Matrix4().makeRotationZ(sx * 0.18)).multiply(new THREE.Matrix4().makeScale(0.022, 0.0105, 0.0065)));
    }
  }
  if (v.colete) {
    MA.cor.set('#0e0e10');
    for (let y = yTopo - 0.09; y > 1.04; y -= 0.065) { const pt = frenteEm(base, 0, y); if (pt) solidoEm(MA, base, new THREE.CylinderGeometry(0.0075, 0.0075, 0.004, 12).rotateX(Math.PI / 2), matrizNaSuperficie(pt, 0.0105 + 0.002)); }
  }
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

// peças da cabeça (cachos, bigode e cavanhaque) vêm de adicionarDetalhesRosto, mais abaixo

const TECIDO_CASACO = { zip: ['poliester', 0.55], bomber: ['poliester', 0.5], moletom: ['moletom', 0.95], cardiga: ['malha', 0.9], blazer: ['sarja', 0.85], casaca: ['espinha', 0.85] };

export function criarPersonagem(slug) {
  const v = { ...PADRAO, ...(VISUAL[slug] || {}) };
  const base = bases[v.corpo];
  const cena = clonarComEsqueleto(base.cena);
  cena.updateMatrixWorld(true);
  const ossos = {};
  let corpoSk = null;
  cena.traverse((o) => {
    if (o.isBone) ossos[o.name] = o;
    if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; }
    if (o.isSkinnedMesh && o.name === base.nomeCorpo) {
      corpoSk = o;
      o.material = materialPele(base, v); // o corpo é só pele: roupa agora é geometria própria
    } else if (o.isMesh && /hair|brow/i.test(o.material.name + o.name)) {
      o.material = materialCabelo(o.material, v.corCabelo);
    }
  });
  vestir(corpoSk, base, v);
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
  if (v.acess) acessoriosCabeca(cena, base, v.acess, cabeca);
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
  return { raiz, corpo: cena, partes: [alvo], base, ossos, modeloQ: {}, ciclo: 0 };
}

// monta as roupas do personagem como SkinnedMesh presas ao mesmo esqueleto do corpo
function vestir(corpoSk, base, v) {
  const g = base.sexo === 'm' ? 0 : 1;
  const add = (geo, mat) => {
    if (!geo) return;
    const m = new THREE.SkinnedMesh(geo, mat);
    m.position.copy(corpoSk.position); m.quaternion.copy(corpoSk.quaternion); m.scale.copy(corpoSk.scale);
    m.bind(corpoSk.skeleton, corpoSk.bindMatrix);
    m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false;
    corpoSk.parent.add(m);
  };
  const ac = v.acess || {}, cas = v.casaco, bx = v.vestido ? { tipo: 'vestido', cor: v.vestido } : v.baixo;
  const corCamiseta = v.vestido || v.camiseta;
  // camiseta (ou vestido, parte de cima)
  if (v.camisa) add(pecaCamisa(base), materialTecido('trama', v.camisa, { rough: 0.85, relevo: 0.8 }));
  else add(pecaCamiseta(base, true), materialTecido('malha', corCamiseta, { rough: 0.9, relevo: 0.7 }));
  if (v.colete) add(pecaColete(base), materialTecido('sarja', v.colete, { rough: 0.8, relevo: 0.8 }));
  if (v.capuzCor) add(pecaCapuz(base), materialTecido('moletom', v.capuzCor, { rough: 0.95, relevo: 0.7 }));
  const partes = [];
  if (cas) {
    const [tec, rough] = TECIDO_CASACO[cas.tipo], c = pecaCasaco(base, cas.tipo, !!cas.capuz, !!ac.relogio);
    add(c.main, materialTecido(tec, cas.cor, { rough, relevo: 0.8 }));
    add(c.rib, materialTecido('canelado', cas.ribana || escurece(cas.cor, 0.8), { rough: 0.95, relevo: 0.9 }));
    partes.push(c.acess);
  }
  const MA = new Malha(true);
  if (bx) {
    const C = CALCA[bx.tipo], c = pecaCalca(base, bx.tipo);
    add(c.main, materialTecido(C.tecido, bx.cor, { rough: C.rough, relevo: 0.8 }));
    add(c.rib, materialTecido('canelado', bx.ribana || escurece(bx.cor, 0.85), { rough: 0.95, relevo: 0.9 }));
    if (bx.cinto) {
      add(pecaCinto(base), materialTecido('couro', bx.cinto, { rough: 0.5, relevo: 0.5 }));
      const pt = frenteEm(base, 0, 1.033);
      if (pt) { MA.cor.set('#c9a227'); solidoEm(MA, base, new THREE.BoxGeometry(0.036, 0.028, 0.005), matrizNaSuperficie(pt, 0.0145)); }
    }
    if (bx.detalhe && C.bolsos) { // frisos de cor nos bolsos cargo
      MA.cor.set(bx.detalhe);
      const rp = base.restPos;
      for (const sx of [-1, 1]) {
        const pt = acerta(base, [sx * 0.7, 0.70, rp.thigh_l.z], [-sx, 0, 0]);
        if (pt) solidoEm(MA, base, new THREE.BoxGeometry(0.129, 0.008, 0.041), matrizNaSuperficie(pt, c.ep + 0.0165, 0, [1, 1, 1], [0, 0, 1]).multiply(new THREE.Matrix4().makeTranslation(0, 0.031, 0)));
      }
    }
    partes.push(c.acess);
  }
  if (v.meia) add(pecaMeia(base, v.meia.tipo), materialTecido('meia', v.meia.cor, { rough: v.meia.tipo === 'calca' ? 0.5 : 0.9, relevo: 0.5 }));
  const sap = v.sapato;
  if (sap) {
    add(pecaSapato(base, sap.tipo), materialTecido(sap.tipo === 'bota' || sap.tipo === 'social' ? 'couro' : 'trama', sap.cor, { rough: SAPATO[sap.tipo].rough, relevo: sap.tipo === 'tenis' || sap.tipo === 'tenisAlto' ? 0.8 : 0.5 }));
    acessoriosSapato(MA, base, sap);
  }
  lacoEColete(MA, base, v);
  acessoriosCorpo(MA, base, ac, (cas ? CASACO[cas.tipo].eT[g] : 0.01) + 0.004);
  const lista = [...partes.filter(Boolean)];
  if (MA.p.length) lista.push(MA.geo(base));
  if (lista.length) add(mergeGeometries(lista.length === 1 ? [lista[0]] : lista), matAcess);
}


// ---------- poses e movimento ----------
const ORDEM_OSSOS = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head',
  'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r',
  'thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r'];
const TORSO = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'Head'];
const SENTADO = new Set(['parado', 'trabalhando', 'concluido']);
const MODOS_BRACO = ['solto', 'gesto', 'juntas', 'bolso', 'aponta', 'andar', 'digitar', 'descanso', 'queixo', 'comemora'];
const lerp = (a, b, k) => a + (b - a) * k;
const rnd = (a, b) => a + Math.random() * (b - a);
const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
// ruído suave em [-1, 1]
const rn = (x, seed = 0) => { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return (hash(i + seed * 17.3) * 2 - 1) * (1 - u) + (hash(i + 1 + seed * 17.3) * 2 - 1) * u; };
// mola criticamente amortecida: aproxima o valor do alvo sem pancada nem ultrapassar
function mola(A, nome, alvo, w, dt) {
  let s = A.m[nome];
  if (!s) { A.m[nome] = [alvo, 0]; return alvo; }
  const n = Math.max(1, Math.ceil(dt / 0.016)), h = dt / n;
  for (let i = 0; i < n; i++) { s[1] += (w * w * (alvo - s[0]) - 2 * w * s[1]) * h; s[0] += s[1] * h; }
  return s[0];
}
// ponta do pé (+ = para baixo) ao longo do passo: calcanhar toca → pé assenta → calcanhar sobe → ponta empurra
function pePasso(ph) {
  const x = ((ph + Math.PI / 2) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI / 2;
  if (x < Math.PI / 2) return 0.15 - 0.45 * Math.sin(x);
  const u = x - Math.PI / 2;
  return -0.3 * (1 - suave(0, 0.85, u)) + 0.6 * suave(2.0, Math.PI, u);
}

const _v = new THREE.Vector3(), _q = new THREE.Quaternion(), _inv = new THREE.Quaternion(), _dq = new THREE.Quaternion();

export function posar(p, pose, t, fase, dt) {
  const b = p.base;
  dt = Math.min(Math.max(dt || 0.016, 0.001), 0.1);
  let A = p.anim;
  const novo = !A;
  if (novo) A = p.anim = { m: {}, ultCiclo: p.ciclo || 0, fp: 0, velEst: 1.4, tOlhar: 0, olhar: [0, 0], tApoio: 0, apoio: 1, tModo: 0, modoPe: 'solto', bolso2: true,
    tSit: 0, modoSit: 'normal', poseAnt: pose, sinal: hash(fase * 3.1) < 0.5 ? -1 : 1, pref: Math.floor(hash(fase * 7.1) * 4) };
  if (A.poseAnt !== pose) { A.tOlhar = 0; A.tModo = 0; A.tSit = 0; A.poseAnt = pose; }
  const U = b.cima, F = b.frente, Lt = b.esquerda;
  const sentado = SENTADO.has(pose), andando = pose === 'andando';
  const rot = (ax, ang) => new THREE.Quaternion().setFromAxisAngle(ax, ang);
  const comp = (yaw, roll, pitch) => rot(U, yaw).multiply(rot(F, roll)).multiply(rot(Lt, pitch)); // pitch + = inclina para a frente

  // ---- parâmetros suavizados ----
  const S = mola(A, 'S', sentado ? 1 : 0, 4.2, dt);        // 1 = sentado, 0 = em pé
  const Wk = mola(A, 'W', andando ? 1 : 0, 8, dt);          // peso do andar
  const dC = Math.max(0, (p.ciclo || 0) - A.ultCiclo); A.ultCiclo = p.ciclo || 0;
  let velAlvo = 1.4;
  if (p.vel > 0) velAlvo = p.vel;
  else { A.velEst += (dC / (6.2 * dt) - A.velEst) * Math.min(1, dt * 8); if (andando && A.velEst > 0.3) velAlvo = A.velEst; }
  const vel = mola(A, 'vel', velAlvo, 6, dt);
  const u = grampo(vel / 1.4, 0.5, 2), corre = suave(2.6, 3.6, vel);
  const compPasso = vel <= 2 ? 1.05 * vel : 2.1 + (vel - 2) * 0.45;   // metros por ciclo completo (2 passos)
  A.fp += dC / 6.2 * Math.PI * 2 / Math.max(0.6, compPasso);          // fase do passo integrada pela distância andada
  const fp = A.fp;

  // sorteios em intervalos irregulares (olhar, apoio, gestos)
  if (t > A.tApoio) { A.apoio = -A.apoio; A.tApoio = t + rnd(3.5, 8); }
  if (t > A.tModo) {
    const lista = ['solto', 'gesto', 'juntas', 'bolso'];
    A.modoPe = Math.random() < 0.4 ? lista[A.pref] : lista[Math.floor(Math.random() * 4)];
    A.bolso2 = Math.random() < 0.6; A.tModo = t + rnd(3.5, 9);
  }
  if (t > A.tSit) {
    const r = Math.random(); A.modoSit = r < 0.55 ? 'normal' : (r < 0.8 ? 'recosta' : 'queixo'); A.tSit = t + rnd(5, 14);
  }
  if (t > A.tOlhar) {
    A.tOlhar = t + rnd(1.2, 4.5);
    const r = Math.random(), lado = () => rnd(-0.9, 0.9);
    if (pose === 'trabalhando') { A.olhar = r < 0.78 ? [rnd(-0.1, 0.1), 0.2 + rnd(-0.03, 0.05)] : [lado() * 0.9, rnd(-0.05, 0.12)]; if (r < 0.78) A.tOlhar = t + rnd(2, 6); }
    else if (pose === 'parado') A.olhar = r < 0.4 ? [0, 0.12] : [lado(), rnd(-0.1, 0.15)];
    else if (pose === 'concluido') A.olhar = [rnd(-0.3, 0.3), -0.2];
    else if (pose === 'conversando') A.olhar = [rnd(-0.25, 0.25), rnd(-0.05, 0.1)];
    else if (pose === 'apontando') A.olhar = [-0.25, 0];
    else if (pose === 'olhando_janela') A.olhar = [A.sinal * rnd(0.8, 1.0), rnd(-0.03, 0.06)];
    else if (andando) A.olhar = [rnd(-0.1, 0.1), 0];
    else A.olhar = r < 0.4 ? [rnd(-0.15, 0.15), 0] : [lado(), rnd(-0.1, 0.1)];
  }
  const gy = mola(A, 'gy', A.olhar[0], 9, dt), gp0 = mola(A, 'gp', A.olhar[1], 9, dt);

  // modo dos braços: pesos suavizados de cada gesto/pose
  let alvoModo = 'solto';
  if (andando) alvoModo = 'andar';
  else if (pose === 'em_pe') alvoModo = A.modoPe;
  else if (pose === 'conversando') alvoModo = 'gesto';
  else if (pose === 'apontando') alvoModo = 'aponta';
  else if (pose === 'olhando_janela') alvoModo = A.modoPe === 'gesto' ? 'juntas' : A.modoPe;
  else if (pose === 'trabalhando') alvoModo = 'digitar';
  else if (pose === 'parado') alvoModo = A.modoSit === 'queixo' ? 'queixo' : 'descanso';
  else if (pose === 'concluido') alvoModo = 'comemora';
  const mw = {}; let soma = 0;
  for (const m of MODOS_BRACO) { mw[m] = Math.max(0, mola(A, 'm_' + m, m === alvoModo ? 1 : 0, 5.5, dt)); soma += mw[m]; }
  const conv = mw.gesto;

  // ---- tronco e quadril ----
  const apoioV = mola(A, 'apoio', A.apoio, 3.2, dt);
  const resp = Math.sin(t * 1.6 + fase) * 0.012;
  const lenBase = grampo(0.03 + 0.055 * (vel - 1.2), 0.02, 0.26);
  const modoSitAlvo = pose === 'trabalhando' ? 0.10 + 0.03 * rn(t * 0.4 + fase) : (pose === 'concluido' ? -0.12 : (A.modoSit === 'recosta' ? -0.12 : (A.modoSit === 'queixo' ? 0.15 : 0.03)));
  const leanSit = mola(A, 'leanSit', modoSitAlvo, 3.5, dt);
  const leanPe = Wk * lenBase + (1 - Wk) * (0.01 * rn(t * 0.3 + fase) + (pose === 'olhando_janela' ? 0.0 : 0));
  const transLean = 0.45 * Math.sin(Math.PI * Math.pow(grampo(1 - S, 0, 1), 0.6));  // inclina à frente ao levantar/sentar
  const lean = lerp(leanPe, leanSit, S) + transLean + resp;
  const Ay = (0.10 + 0.08 * corre) * (0.7 + 0.3 * u);
  const yawP = (-Ay * Math.sin(fp) + (1 - Wk) * 0.03 * rn(t * 0.3 + fase)) * Wk + (1 - Wk) * 0.03 * rn(t * 0.3 + fase);
  const yawC = 0.9 * Ay * Math.sin(fp) * Wk + 0.2 * gy + S * 0.05 * rn(t * 0.35 + fase);
  const concW = mw.comemora;
  const rollP = Wk * 0.065 * -Math.cos(fp) + (1 - Wk) * (1 - S) * 0.045 * apoioV;
  const rollC = -0.6 * rollP + concW * 0.07 * Math.sin(t * 3.5 + fase) + 0.015 * rn(t * 0.4 + fase * 2);
  const pitchP = 0.2 * lean * (1 - S) + 0.05 * lean * S;

  const alvos = {};
  alvos.pelvis = comp(yawP, rollP, pitchP).multiply(b.restQ.pelvis);
  [['spine_01', 0.35], ['spine_02', 0.7], ['spine_03', 1]].forEach(([n, f]) => {
    alvos[n] = comp(lerp(yawP, yawC, f), lerp(rollP, rollC, f), lerp(pitchP, lean, f)).multiply(b.restQ[n]);
  });
  // cabeça: olhar absoluto (estável mesmo com o corpo balançando)
  const gp = gp0 + conv * 0.07 * Math.sin(t * 2.6 + fase) + 0.015 * rn(t * 0.9 + fase * 3);
  const gyaw = gy + 0.02 * rn(t * 0.8 + fase * 5);
  const inclHead = 0.04 * rn(t * 0.5 + fase) + (alvoModo === 'queixo' ? 0.12 : 0);
  alvos.neck_01 = comp(0.4 * gyaw, 0.4 * inclHead, 0.4 * gp).multiply(b.restQ.neck_01);
  alvos.Head = comp(gyaw, inclHead, gp).multiply(b.restQ.Head);

  const mq = p.modeloQ, k = novo ? 1 : Math.min(1, dt * 28);
  const aplica = (nome) => {
    const osso = p.ossos[nome];
    if (!osso) return;
    const pai = b.pais[nome];
    const paiQ = (pai && mq[pai]) || (pai ? b.restQ[pai] : b.paiFixoQ);
    if (alvos[nome]) { _inv.copy(paiQ).invert(); _q.copy(_inv).multiply(alvos[nome]); osso.quaternion.slerp(_q, k); }
    else osso.quaternion.copy(b.restLocal[nome]);
    mq[nome] = (mq[nome] || new THREE.Quaternion()).copy(paiQ).multiply(osso.quaternion);
  };
  TORSO.forEach(aplica);

  // ---- braços (seguem a rotação do tronco) ----
  _dq.copy(mq.spine_03).multiply(_inv.copy(b.restQ.spine_03).invert());
  const seguir = new THREE.Quaternion().slerp(_dq, 0.75);
  const Sw = lerp(0.42 * (0.6 + 0.4 * u), 0.95, corre), bb = lerp(0.22, 1.25, corre), bv = lerp(0.25, 0.3, corre);
  const ph = (lado) => fp + (lado > 0 ? 0 : Math.PI);
  const dirV = (a, lado) => _v.copy(Lt).multiplyScalar(a[0] * lado).addScaledVector(U, a[1]).addScaledVector(F, a[2]).applyQuaternion(seguir).normalize().clone();
  for (const [lado, s] of [[1, 'l'], [-1, 'r']]) {
    const up = [0, 0, 0], lo = [0, 0, 0];
    const add = (w, uu, ll) => { if (w < 1e-3) return; for (let i = 0; i < 3; i++) { up[i] += w * uu[i]; lo[i] += w * ll[i]; } };
    const solto = [[0.13 + 0.01 * Math.sin(t * 1.6 + fase), -0.97, 0.04], [-0.06, -0.85, 0.45]];
    const descanso = [[0.12, -0.95, 0.2], [-0.25, -0.5 + 0.02 * resp * 40, 0.85]];
    add(mw.solto, ...solto);
    if (mw.gesto > 1e-3) {
      const amp = lado < 0 ? 1 : 0.55, phg = t * 2.1 + fase + (lado < 0 ? 0 : 1.6), env = grampo(0.55 + 0.7 * rn(t * 0.45 + fase + lado), 0, 1);
      add(mw.gesto, [0.2 + 0.1 * env, -0.8 + 0.25 * env, 0.45 + 0.12 * env],
        [-0.4 + 0.3 * Math.sin(phg) * amp * env, -0.55 + 0.75 * env + 0.25 * Math.sin(phg * 0.7 + 1) * amp * env, 0.8]);
    }
    add(mw.juntas, [0.10, -0.88, 0.32], [-0.80, -0.12 + 0.03 * Math.sin(t * 1.6 + fase), 0.62]);
    if (lado > 0 || A.bolso2) add(mw.bolso, [0.12, -0.98, -0.12], [-0.2, -0.9, 0.40]); else add(mw.bolso, ...solto);
    if (lado < 0) add(mw.aponta, [0.35, -0.12, 0.95], [0.33, 0.04 + 0.02 * Math.sin(t * 3), 0.95]); else add(mw.aponta, ...solto);
    if (mw.andar > 1e-3) {
      const al = -Sw * Math.sin(ph(lado)) + 0.05, be = bb + bv * (0.5 + 0.5 * al / Sw);
      add(mw.andar, [0.12 + 0.05 * corre, -Math.cos(al), Math.sin(al)], [-0.1 - 0.15 * corre, -Math.cos(al + be), Math.sin(al + be)]);
    }
    if (mw.digitar > 1e-3) {
      const e1 = grampo(1.4 * rn(t * 0.5 + fase * 1.3 + lado * 5) + 0.25, 0, 1), e2 = grampo(1.4 * rn(t * 0.43 + fase + lado * 9 + 3) + 0.2, 0, 1);
      const wob = Math.sin(t * 15 + fase + lado * 1.9) * 0.06 * e1 + Math.sin(t * 9.3 + lado) * 0.03 * e2;
      add(mw.digitar, [0.14, -0.72 + 0.02 * rn(t * 0.6 + lado), 0.6], [-0.32 + 0.05 * rn(t * 0.7 + lado) + (lado < 0 ? 0.1 * Math.sin(t * 0.9 + fase) * (1 - e1) : 0), -0.12 + wob, 0.95]);
    }
    add(mw.descanso, ...descanso);
    if (lado < 0) add(mw.queixo, [0.04, -0.62, 0.74], [-0.30, 0.88, 0.28]); else add(mw.queixo, ...descanso);
    add(mw.comemora, [0.55, 0.8, 0.05], [-0.2 + 0.5 * Math.sin(t * 7.5 + lado * 1.7), 0.9, 0.0]);
    alvos[`upperarm_${s}`] = new THREE.Quaternion().setFromUnitVectors(b.restDir[`upperarm_${s}`], dirV(up, lado)).multiply(b.restQ[`upperarm_${s}`]);
    alvos[`lowerarm_${s}`] = new THREE.Quaternion().setFromUnitVectors(b.restDir[`lowerarm_${s}`], dirV(lo, lado)).multiply(b.restQ[`lowerarm_${s}`]);
  }

  // ---- pernas ----
  const Aw = lerp(0.30 + 0.12 * u, 0.85, corre), Kw = lerp(1.0, 1.9, corre);
  const qYaw = rot(U, yawP);
  const lens = b.lens || (b.lens = { l1: b.restPos.thigh_l.distanceTo(b.restPos.calf_l), l2: b.restPos.calf_l.distanceTo(b.restPos.foot_l) });
  const cadeia = [];
  for (const [lado, s] of [[1, 'l'], [-1, 'r']]) {
    const phi = ph(lado);
    const thW = Aw * Math.sin(phi), knW = 0.04 + Kw * Math.pow(Math.max(0, Math.cos(phi + 0.35)), 1.3) + 0.16 * Math.max(0, -Math.cos(phi));
    const carga = (apoioV * lado + 1) / 2;
    const thI = 0.10 * (1 - carga), knI = 0.16 * (1 - carga), latI = 0.05 + 0.08 * (1 - carga);
    const thSt = lerp(thI, thW, Wk), knSt = lerp(knI, knW, Wk), latSt = lerp(latI, 0.05, Wk);
    cadeia.push(lens.l1 * Math.cos(thSt) + lens.l2 * Math.cos(thSt - knSt));
    const thSit = 1.40 + 0.04 * rn(t * 0.2 + lado * 3 + fase), latSit = 0.06 + 0.04 * (1 + rn(t * 0.17 + lado + fase)), calfSit = 0.1 + 0.03 * rn(t * 0.23 + lado + fase);
    const th = lerp(thSt, thSit, S), calf = lerp(thSt - knSt, calfSit, S), lat = lerp(latSt, latSit, S);
    const d1 = _v.copy(Lt).multiplyScalar(lat * lado).addScaledVector(U, -Math.cos(th)).addScaledVector(F, Math.sin(th)).applyQuaternion(qYaw).normalize().clone();
    const d2 = _v.copy(Lt).multiplyScalar(lat * 0.4 * lado).addScaledVector(U, -Math.cos(calf)).addScaledVector(F, Math.sin(calf)).applyQuaternion(qYaw).normalize().clone();
    alvos[`thigh_${s}`] = new THREE.Quaternion().setFromUnitVectors(b.restDir[`thigh_${s}`], d1).multiply(b.restQ[`thigh_${s}`]);
    alvos[`calf_${s}`] = new THREE.Quaternion().setFromUnitVectors(b.restDir[`calf_${s}`], d2).multiply(b.restQ[`calf_${s}`]);
    // pé: acompanha o chão (absoluto); sentado bate o pé de vez em quando
    const toque = lado < 0 ? Math.max(0, rn(t * 0.25 + fase) - 0.2) * -0.3 * Math.abs(Math.sin(t * 7)) : 0;
    const pitchPe = lerp(Wk * pePasso(phi) * (0.7 + 0.3 * corre), toque, S);
    alvos[`foot_${s}`] = rot(U, 0.1 * lado).multiply(rot(Lt, pitchPe)).multiply(b.restQ[`foot_${s}`]);
  }
  // altura do corpo: o pé de apoio fica no chão (sobe e desce naturalmente ao andar); sentado = pelve no assento
  const yPe = (Math.max(cadeia[0], cadeia[1]) - (lens.l1 + lens.l2)) * lerp(1, 0.8, Wk) + Wk * corre * 0.04 * Math.abs(Math.sin(fp));
  const ySent = 0.58 - b.alturaPelve + concW * 0.012 * Math.abs(Math.sin(t * 6));
  p.corpo.position.y = lerp(yPe, ySent, S);
  p.corpo.position.x = (1 - Wk) * (1 - S) * 0.022 * apoioV + Wk * 0.018 * -Math.cos(fp); // desloca o quadril sobre a perna de apoio

  ORDEM_OSSOS.filter((n) => !TORSO.includes(n)).forEach(aplica);
}
