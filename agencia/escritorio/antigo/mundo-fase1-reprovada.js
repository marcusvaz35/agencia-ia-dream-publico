// Escritório da Agência (FASE 1 — "Agent Office"): UM andar, noite com luz quente.
// Planta (x → leste, z → sul/câmera):  Gerência + Lounge + Cozinha + Reunião ao norte, corredor de vidro no meio,
// Recepção + Salão aberto (baias) ao sul. Tudo gerado por código (sem modelos de terceiros).
// API usada por escritorio.js: criarMundo(equipe) → { cena, colisores, salas, pois, zonas, rota, atualizar, definirNoite, telaCerebro, limites, centro }
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export const SALAS = {}; // nomes das zonas (e baias) para a interface

// ---------- medidas da planta ----------
const X0 = -20, X1 = 16, Z0 = -13, Z1 = 13;     // contorno externo
const CZ0 = -1.5, CZ1 = 1.5;                    // corredor central
const XG = -8.5, XL = 2.5, XC = 10, XR = -8;    // divisas: gerência|lounge, lounge|cozinha, cozinha|reunião, recepção|salão
const ALT = 2.7;

export const mat = (cor, rug = 0.7, met = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, metalness: met, ...extra });

function canvasTex(w, h, desenhar, repetir) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  desenhar(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repetir) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repetir); }
  return t;
}
const rep = (tex, rx, rz) => { const t = tex.clone(); t.needsUpdate = true; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, rz); return t; };
let semente = 7; const alea = () => { semente = (semente * 16807) % 2147483647; return (semente - 1) / 2147483646; };

// ---------- texturas ----------
function texMadeira(base = [206, 166, 122]) { // piso de madeira clara em espinha (chevron)
  return canvasTex(256, 256, (g, w, h) => {
    const P = 128, B = 16;
    g.fillStyle = '#7a5230'; g.fillRect(0, 0, w, h);
    const cor = (k, m) => { const v = ((k * 37 + m * 91) % 17) / 17; const f = 0.86 + v * 0.26; return `rgb(${base[0] * f | 0},${base[1] * f | 0},${base[2] * f | 0})`; };
    for (let px = 0; px < w; px += P) for (let half = 0; half < 2; half++) for (let k = -4; k < h / B + 4; k++) {
      const xa = half * 64, xb = xa + 64;
      const f = (x) => (half === 0 ? x * 0.5 : (128 - x) * 0.5);
      const kk = ((k % 16) + 16) % 16;
      g.fillStyle = cor(kk, half);
      g.beginPath();
      g.moveTo(px + xa, f(xa) + B * k); g.lineTo(px + xb, f(xb) + B * k);
      g.lineTo(px + xb, f(xb) + B * (k + 1)); g.lineTo(px + xa, f(xa) + B * (k + 1)); g.closePath(); g.fill();
      g.strokeStyle = 'rgba(40,22,10,.35)'; g.lineWidth = 1.2; g.stroke();
    }
  });
}
function texCarpete(cor = [96, 28, 38]) { // carpete vermelho-vinho
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = `rgb(${cor[0]},${cor[1]},${cor[2]})`; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 5000; i++) { const v = alea() * 0.5 - 0.25; g.fillStyle = v > 0 ? `rgba(255,170,150,${v * 0.22})` : `rgba(0,0,0,${-v * 0.5})`; g.fillRect(alea() * w, alea() * h, 2, 2); }
  });
}
function texLadrilho() {
  return canvasTex(128, 128, (g, w, h) => {
    g.fillStyle = '#b9b6ae'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#aaa79e'; g.fillRect(0, 0, w / 2, h / 2); g.fillRect(w / 2, h / 2, w / 2, h / 2);
    g.strokeStyle = '#a8a59b'; g.lineWidth = 2; g.strokeRect(0, 0, w, h); g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke();
  });
}
function texGrama() {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#0d1c14'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 3500; i++) { g.fillStyle = `rgba(${20 + alea() * 30 | 0},${50 + alea() * 40 | 0},${28 + alea() * 20 | 0},${0.25 + alea() * 0.3})`; g.fillRect(alea() * w, alea() * h, 2 + alea() * 3, 2 + alea() * 3); }
  });
}
function texCalcada() {
  return canvasTex(128, 128, (g, w, h) => {
    g.fillStyle = '#7d7f86'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(255,255,255,${alea() * 0.06})`; g.fillRect(alea() * w, alea() * h, 3, 3); }
    g.strokeStyle = '#5c5e65'; g.lineWidth = 3; g.strokeRect(0, 0, w, h);
  });
}
function texTapete(c1, c2) {
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = c1; g.fillRect(0, 0, w, h);
    g.strokeStyle = c2; g.lineWidth = 10; g.strokeRect(14, 14, w - 28, h - 28);
    g.lineWidth = 3; g.strokeRect(34, 34, w - 68, h - 68);
    g.fillStyle = c2; g.globalAlpha = 0.35; g.beginPath(); g.arc(w / 2, h / 2, 50, 0, 7); g.fill();
  });
}
function texJanelas() { // parede externa: reboco escuro + faixas de janela que brilham (mapa emissivo à parte)
  const cor = canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = '#4a4036'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(0,0,0,${alea() * 0.12})`; g.fillRect(alea() * w, alea() * h, 3, 3); }
    g.fillStyle = '#1d2330'; g.fillRect(20, 26, 216, 66);
    g.fillStyle = '#2b2118'; g.fillRect(126, 26, 4, 66); g.fillRect(20, 58, 216, 3);
  });
  const emi = canvasTex(256, 128, (g, w, h) => {
    g.fillStyle = '#000'; g.fillRect(0, 0, w, h);
    const gr = g.createLinearGradient(0, 26, 0, 92); gr.addColorStop(0, '#ffb45c'); gr.addColorStop(1, '#c4742a');
    g.fillStyle = gr; g.fillRect(20, 26, 216, 66);
    g.fillStyle = '#000'; g.fillRect(126, 26, 4, 66); g.fillRect(20, 58, 216, 3);
  });
  return { cor, emi };
}
function texPersiana() { // vidro com persiana horizontal (parte de cima mais fechada)
  return canvasTex(64, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h);
    for (let y = 0; y < h * 0.62; y += 8) { g.fillStyle = 'rgba(214,196,164,0.86)'; g.fillRect(0, y, w, 5.5); g.fillStyle = 'rgba(90,70,50,0.5)'; g.fillRect(0, y + 5.5, w, 1.5); }
    g.fillStyle = 'rgba(140,190,215,0.16)'; g.fillRect(0, h * 0.62, w, h * 0.38);
  });
}
function texPlaca(texto, sub) {
  return canvasTex(1024, 256, (g, w, h) => {
    g.fillStyle = '#2a1a10'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#c9975a'; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = '#f4ead9'; g.font = '800 104px Inter, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(texto, w / 2, h / 2 - 14);
    g.fillStyle = '#d8a867'; g.font = '600 34px Inter, system-ui, sans-serif'; g.fillText(sub, w / 2, h - 58);
  });
}
function texRelatorio() { // telão "RELATÓRIO DO PROJETO" (barras abstratas, sem números inventados)
  return canvasTex(1024, 576, (g, w, h) => {
    g.fillStyle = '#0c1220'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#1b2742'; g.fillRect(0, 0, w, 84);
    g.fillStyle = '#fff'; g.font = '800 46px Inter, system-ui, sans-serif'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText('RELATÓRIO DO PROJETO', 40, 44);
    g.fillStyle = '#f59e0b'; g.fillRect(w - 180, 26, 140, 32);
    const cores = ['#38bdf8', '#34d399', '#f59e0b', '#f472b6'];
    for (let c = 0; c < 4; c++) {
      const x = 50 + c * 235; g.fillStyle = '#16203a'; g.fillRect(x, 120, 205, 150);
      g.fillStyle = cores[c]; g.fillRect(x + 14, 134, 90, 12);
      g.fillStyle = 'rgba(255,255,255,.25)'; g.fillRect(x + 14, 160, 150, 8); g.fillRect(x + 14, 178, 110, 8);
    }
    for (let i = 0; i < 12; i++) { const bh = 40 + ((i * 53) % 150); g.fillStyle = cores[i % 4]; g.fillRect(60 + i * 38, 540 - bh, 26, bh); }
    g.strokeStyle = '#38bdf8'; g.lineWidth = 5; g.beginPath(); for (let i = 0; i < 12; i++) { const y = 470 - i * 16 - ((i * 37) % 30); i ? g.lineTo(540 + i * 38 * 0.9, y - 20) : g.moveTo(540, y); } g.stroke();
  });
}
function texQuadroGrafico() { // flip-chart / quadro com gráfico
  return canvasTex(256, 320, (g, w, h) => {
    g.fillStyle = '#f5f3ec'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#2c3a55'; g.lineWidth = 4; g.beginPath(); g.moveTo(30, 40); g.lineTo(30, 270); g.lineTo(230, 270); g.stroke();
    g.strokeStyle = '#c4382e'; g.lineWidth = 6; g.beginPath(); g.moveTo(40, 240); g.lineTo(90, 200); g.lineTo(130, 215); g.lineTo(180, 120); g.lineTo(222, 70); g.stroke();
    g.fillStyle = '#2f7d6b'; for (let i = 0; i < 4; i++) g.fillRect(48 + i * 44, 270 - 30 - i * 28, 24, 30 + i * 28);
  });
}
function texAvisos() { // quadro de avisos de cortiça
  return canvasTex(256, 192, (g, w, h) => {
    g.fillStyle = '#b5834f'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(${60 + alea() * 40 | 0},35,15,${alea() * 0.25})`; g.fillRect(alea() * w, alea() * h, 3, 2); }
    const cs = ['#fff6d6', '#cfe8ff', '#ffd1d1', '#d6ffd9', '#fff'];
    for (let i = 0; i < 9; i++) { g.fillStyle = cs[i % 5]; g.save(); g.translate(20 + (i % 3) * 78, 18 + Math.floor(i / 3) * 56); g.rotate((alea() - 0.5) * 0.2); g.fillRect(0, 0, 58, 44); g.fillStyle = '#c33'; g.fillRect(26, -2, 6, 6); g.restore(); }
  });
}
function texGlow() { // piscina de luz no chão
  return canvasTex(128, 128, (g, w, h) => {
    const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
    r.addColorStop(0, 'rgba(255,190,110,1)'); r.addColorStop(0.45, 'rgba(255,150,70,.45)'); r.addColorStop(1, 'rgba(255,120,40,0)');
    g.fillStyle = r; g.fillRect(0, 0, w, h);
  });
}

export function criarMundo(equipe) {
  const cena = new THREE.Scene();
  const neon = [], paredes = [], colisores = [], animados = [], pools = [], luzesPonto = [];
  const grupo = (x, z, rot = 0, y = 0, p = cena) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rot; p.add(g); return g; };
  const caixa = (w, h, d, m, x, y, z, p = cena, sombra = true) => {
    const me = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    me.position.set(x, y + h / 2, z); me.castShadow = sombra; me.receiveShadow = true; p.add(me); return me;
  };
  const caixaR = (w, h, d, m, x, y, z, p = cena, r = 0.04) => {
    const me = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001)), m);
    me.position.set(x, y + h / 2, z); me.castShadow = true; me.receiveShadow = true; p.add(me); return me;
  };
  const cil = (r1, r2, h, m, x, y, z, p = cena, seg = 20) => {
    const me = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), m);
    me.position.set(x, y + h / 2, z); me.castShadow = true; me.receiveShadow = true; p.add(me); return me;
  };
  const emissivo = (cor, k = 1.4) => { const m = new THREE.MeshStandardMaterial({ color: cor, emissive: cor, emissiveIntensity: k, roughness: 0.5 }); neon.push(m); return m; };
  const colisor = (x, z, w, d) => colisores.push({ x0: x - w / 2, x1: x + w / 2, z0: z - d / 2, z1: z + d / 2 });
  // colisor de peça girada (rot múltiplo de 90°)
  const colisorR = (x, z, w, d, rot) => { const q = Math.abs(Math.sin(rot)) > 0.7; colisor(x, z, q ? d : w, q ? w : d); };

  // ---------- materiais (paleta quente: madeira, vinho, bege, verde-azulado, preto fosco) ----------
  const PRETO = mat('#15161a', 0.75, 0.15), CINZA = mat('#383b43', 0.6, 0.25), METAL = mat('#a4a9b2', 0.35, 0.8);
  const MAD = mat('#b27a45', 0.55), MAD_ESC = mat('#5a3620', 0.6), MAD_CL = mat('#d2a56d', 0.6);
  const TEAL = mat('#3d9399', 0.85), TEAL_ESC = mat('#2a6a70', 0.85), QUADRO = mat('#3a3640', 0.6, 0.3);
  const BEGE = mat('#d9c8aa', 0.9), BRANCO = mat('#eeeae1', 0.65), VINHO = mat('#6b2430', 0.85);
  const LARANJA = mat('#e0702a', 0.9), VERMELHO = mat('#b3262c', 0.75), AZUL = mat('#2b5aa8', 0.9), VERDE_F = mat('#2f8a52', 0.8), VERDE_F2 = mat('#3ca060', 0.8);
  const VASO = mat('#e4ddd0', 0.7);
  const vidroBase = new THREE.MeshStandardMaterial({ color: 0x9cc7e0, transparent: true, opacity: 0.16, roughness: 0.05, metalness: 0.1, depthWrite: false, side: THREE.DoubleSide });
  const texPers = texPersiana();
  const vidroMats = [];
  const vidroPers = (comp) => { // vidro com persiana, textura repetida conforme o comprimento
    const m = new THREE.MeshBasicMaterial({ map: rep(texPers, Math.max(1, comp / 1.6), 1), transparent: true, depthWrite: false, side: THREE.DoubleSide });
    vidroMats.push(m); return m;
  };

  // ---------- equipe e baias ----------
  const gerente = equipe.find((e) => e.slug === 'gerente-geral') || equipe[0];
  const demais = equipe.filter((e) => e !== gerente);
  const lados = 4, cols = Math.max(4, Math.ceil(demais.length / lados) + 1); // sobra sempre 1 coluna de baias livres (próximos contratados)
  const PITCH = 1.8, BX0 = -4.2;
  const FIM_BAIAS = BX0 + (cols - 1) * PITCH + 0.9;
  const limites = { x0: X0, x1: X1, z0: Z0, z1: Z1 };
  const centro = new THREE.Vector3((X0 + X1) / 2, 0, 0);

  // ---------- céu, chão, calçada, árvores ----------
  const ceuDia = new THREE.Color(0xc9dcef), ceuNoite = new THREE.Color(0x070b16);
  cena.background = ceuNoite.clone();
  cena.fog = new THREE.Fog(0x070b16, 75, 200);
  const gramaTex = texGrama();
  const gramaM = new THREE.MeshStandardMaterial({ map: rep(gramaTex, 80, 80), roughness: 1 });
  const grama = new THREE.Mesh(new THREE.PlaneGeometry(500, 500), gramaM);
  grama.rotation.x = -Math.PI / 2; grama.position.y = -0.04; grama.receiveShadow = true; cena.add(grama);
  const calcadaTex = texCalcada();
  const calcada = (x0, z0, x1, z1) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), new THREE.MeshStandardMaterial({ map: rep(calcadaTex, (x1 - x0) / 2, (z1 - z0) / 2), roughness: 0.9 }));
    m.rotation.x = -Math.PI / 2; m.position.set((x0 + x1) / 2, -0.01, (z0 + z1) / 2); m.receiveShadow = true; cena.add(m);
  };
  calcada(X0 - 3, Z1, X1 + 3.5, Z1 + 3.2);                // frente
  calcada(X1, Z0 - 3, X1 + 3.5, Z1);                       // lado leste
  calcada(X0 - 3, Z0 - 3, X0, Z1);                         // lado oeste
  calcada(-15.4, Z1 + 3.2, -12.6, Z1 + 12);                // caminho da entrada
  // árvores escuras em volta (instanciadas: barato)
  { const N = 150, copa = new THREE.InstancedMesh(new THREE.ConeGeometry(1.5, 4.2, 7), mat('#1d4a30', 0.95), N * 2), tronco = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.18, 0.24, 1.2, 6), mat('#2a1c12', 1), N);
    const m4 = new THREE.Matrix4(), cor = new THREE.Color(); let k = 0, t = 0;
    while (t < N) {
      const x = X0 - 30 + alea() * (X1 - X0 + 60), z = Z0 - 28 + alea() * (Z1 - Z0 + 56);
      if (x > X0 - 7 && x < X1 + 8 && z > Z0 - 7 && z < Z1 + 15) continue; // longe do prédio, calçada e entrada
      const s = 0.65 + alea() * 0.8;
      m4.makeScale(s, s, s); m4.setPosition(x, 0.6 * s, z); tronco.setMatrixAt(t, m4);
      m4.makeScale(s, s, s); m4.setPosition(x, 2.6 * s, z); copa.setMatrixAt(k, m4); cor.setHSL(0.36 + alea() * 0.06, 0.45, 0.1 + alea() * 0.05); copa.setColorAt(k++, cor);
      m4.makeScale(s * 0.72, s * 0.72, s * 0.72); m4.setPosition(x, 4.3 * s, z); copa.setMatrixAt(k, m4); copa.setColorAt(k++, cor);
      t++;
    }
    copa.count = k; copa.instanceMatrix.needsUpdate = true; if (copa.instanceColor) copa.instanceColor.needsUpdate = true; tronco.instanceMatrix.needsUpdate = true;
    cena.add(copa, tronco); }
  const GLOW = texGlow();
  // postes da calçada
  const postes = [];
  for (let x = X0 - 1; x <= X1 + 3; x += 9) postes.push([x, Z1 + 3.0]);
  postes.push([X1 + 3.0, -6], [X1 + 3.0, 2], [X0 - 2.6, -4], [X0 - 2.6, 6]);
  for (const [x, z] of postes) {
    cil(0.06, 0.07, 3.6, PRETO, x, 0, z, cena, 8);
    const cab = new THREE.Mesh(new THREE.SphereGeometry(0.22, 12, 8), emissivo('#ffc873', 2)); cab.position.set(x, 3.7, z); cena.add(cab);
    pool(x, z, 3.6, 0.5);
  }
  function pool(x, z, r, op = 0.5, cor = '#ffffff') {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), new THREE.MeshBasicMaterial({ map: GLOW, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false, color: cor }));
    m.rotation.x = -Math.PI / 2; m.position.set(x, 0.03, z); m.userData.op = op; cena.add(m); pools.push(m); return m;
  }

  // ---------- pisos ----------
  const texMad = texMadeira(), texCar = texCarpete(), texLad = texLadrilho();
  const piso = (x0, z0, x1, z1, tipo) => {
    const w = x1 - x0, d = z1 - z0; let m;
    if (tipo === 'madeira') m = new THREE.MeshStandardMaterial({ map: rep(texMad, w / 2.2, d / 2.2), roughness: 0.5, metalness: 0.05 });
    else if (tipo === 'carpete') m = new THREE.MeshStandardMaterial({ map: rep(texCar, w / 2.4, d / 2.4), roughness: 0.97 });
    else if (tipo === 'corredor') m = new THREE.MeshStandardMaterial({ map: rep(texMad, w / 2.2, d / 2.2), roughness: 0.5 });
    else m = new THREE.MeshStandardMaterial({ map: rep(texLad, w / 1.1, d / 1.1), roughness: 0.35, metalness: 0.1 });
    const me = new THREE.Mesh(new THREE.PlaneGeometry(w, d), m);
    me.rotation.x = -Math.PI / 2; me.position.set((x0 + x1) / 2, 0.005, (z0 + z1) / 2); me.receiveShadow = true; cena.add(me); return me;
  };
  piso(X0, Z0, XG, CZ0, 'carpete');          // gerência
  piso(XG, Z0, XL, CZ0, 'madeira');          // lounge
  piso(XL, Z0, XC, CZ0, 'ladrilho');         // cozinha
  piso(XC, Z0, X1, CZ0, 'madeira');          // reunião
  piso(X0, CZ0, X1, CZ1, 'madeira');         // corredor (tapete vermelho por cima)
  piso(X0, CZ1, XR, Z1, 'madeira');          // recepção
  piso(XR, CZ1, X1, Z1, 'carpete');          // salão
  { // tapete vermelho do corredor
    const tp = new THREE.Mesh(new THREE.PlaneGeometry(X1 - X0 - 1, 1.3), new THREE.MeshStandardMaterial({ map: rep(texCar, 14, 0.6), roughness: 1, color: '#d9534f' }));
    tp.rotation.x = -Math.PI / 2; tp.position.set((X0 + X1) / 2, 0.012, 0); tp.receiveShadow = true; cena.add(tp); }
  const tapete = (x, z, w, d, c1, c2, rot = 0) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ map: texTapete(c1, c2), roughness: 1 }));
    m.rotation.x = -Math.PI / 2; m.rotation.z = rot; m.position.set(x, 0.018, z); m.receiveShadow = true; cena.add(m);
  };

  // ---------- paredes ----------
  const jan = texJanelas();
  function parede(x0, z0, x1, z1, { tipo = 'vid', normal = null, gaps = [], alt = ALT } = {}) {
    const horiz = Math.abs(z0 - z1) < 1e-6;
    const a = horiz ? Math.min(x0, x1) : Math.min(z0, z1), b = horiz ? Math.max(x0, x1) : Math.max(z0, z1);
    const vaos = gaps.map(([c, l]) => [c - l / 2, c + l / 2]).sort((p, q) => p[0] - q[0]);
    const segs = []; let cur = a;
    for (const [v0, v1] of vaos) { if (v0 > cur) segs.push([cur, v0]); cur = v1; }
    if (cur < b) segs.push([cur, b]);
    for (const [s0, s1] of segs) {
      const comp = s1 - s0; if (comp < 0.05) continue;
      const esp = tipo === 'ext' ? 0.28 : tipo === 'sol' ? 0.16 : 0.07;
      const w = horiz ? comp : esp, d = horiz ? esp : comp;
      const cx = horiz ? (s0 + s1) / 2 : x0, cz = horiz ? z0 : (s0 + s1) / 2;
      const g = grupo(cx, cz);
      if (tipo === 'ext') {
        const mc = new THREE.MeshStandardMaterial({ map: rep(jan.cor, comp / 4, 1), emissiveMap: rep(jan.emi, comp / 4, 1), emissive: 0xffffff, emissiveIntensity: 1.1, roughness: 0.8 });
        mc.userData.janela = true; neon.push(mc);
        const m = new THREE.Mesh(new THREE.BoxGeometry(w, alt, d), mc); m.position.y = alt / 2; m.castShadow = true; m.receiveShadow = true; g.add(m);
        caixa(w + 0.04, 0.1, d + 0.04, PRETO, 0, alt - 0.1, 0, g, false);
      } else if (tipo === 'sol') {
        const m = new THREE.Mesh(new THREE.BoxGeometry(w, alt, d), mat('#cdb99a', 0.9)); m.position.y = alt / 2; m.castShadow = true; m.receiveShadow = true; g.add(m);
        caixa(w + 0.02, 0.9, d + 0.02, MAD_ESC, 0, 0, 0, g, false);
        caixa(w + 0.03, 0.06, d + 0.03, PRETO, 0, alt - 0.06, 0, g, false);
      } else {
        const v = new THREE.Mesh(new THREE.BoxGeometry(w, alt - 0.14, d), vidroPers(comp)); v.position.y = (alt - 0.14) / 2 + 0.1; g.add(v);
        caixa(w + 0.02, 0.1, d + 0.02, QUADRO, 0, 0, 0, g, false);
        caixa(w + 0.02, 0.05, d + 0.02, QUADRO, 0, alt - 0.05, 0, g, false);
        const nPost = Math.max(1, Math.round(comp / 2.4));
        for (let i = 0; i <= nPost; i++) { const o = -comp / 2 + (comp * i) / nPost; caixa(horiz ? 0.05 : esp + 0.02, alt, horiz ? esp + 0.02 : 0.05, QUADRO, horiz ? o : 0, 0, horiz ? 0 : o, g, false); }
      }
      colisor(cx, cz, w, d);
      paredes.push({ g, normal, cx, cz, escala: 1, interna: !normal });
    }
  }
  const N_ = (x, z) => new THREE.Vector2(x, z);
  // contorno externo (opacas; abaixam quando a câmera está do lado de fora)
  parede(X0, Z0, X1, Z0, { tipo: 'ext', normal: N_(0, -1) });
  parede(X0, Z1, X1, Z1, { tipo: 'ext', normal: N_(0, 1), gaps: [[-14, 2.6]] });
  parede(X0, Z0, X0, Z1, { tipo: 'ext', normal: N_(-1, 0) });
  parede(X1, Z0, X1, Z1, { tipo: 'ext', normal: N_(1, 0) });
  // divisórias internas
  parede(X0, CZ0, X1, CZ0, { gaps: [[-14, 1.5], [-7.4, 1.5], [6, 1.5], [13, 1.5]] });        // corredor|norte
  parede(X0, CZ1, XR, CZ1, { tipo: 'sol', gaps: [[-10, 1.7]] });                              // corredor|recepção (parede cheia: placa)
  parede(XR, CZ1, X1, CZ1, { gaps: [[-5, 1.7], [9, 1.7]] });                                  // corredor|salão
  parede(XG, Z0, XG, CZ0, {});                                                                // gerência|lounge
  parede(XL, Z0, XL, CZ0, { gaps: [[-7, 4]] });                                               // lounge|cozinha (abertura larga)
  parede(XC, Z0, XC, CZ0, {});                                                                // cozinha|reunião
  parede(XR, CZ1, XR, Z1, { gaps: [[7, 1.7]] });                                              // recepção|salão

  // ---------- peças genéricas ----------
  function planta(x, z, s = 1, p = cena) {
    const g = grupo(x, z, 0, 0, p);
    cil(0.22 * s, 0.17 * s, 0.4 * s, VASO, 0, 0, 0, g, 14);
    cil(0.2 * s, 0.2 * s, 0.02, mat('#2a1c12', 1), 0, 0.38 * s, 0, g, 12);
    for (let i = 0; i < 6; i++) {
      const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.22 * s, 0), i % 2 ? VERDE_F : VERDE_F2);
      const a = i * 1.05; f.position.set(Math.cos(a) * 0.17 * s, (0.7 + (i % 3) * 0.22) * s, Math.sin(a) * 0.17 * s); f.scale.set(1, 1.4, 1); f.castShadow = true; g.add(f);
    }
    colisor(x, z, 0.5 * s, 0.5 * s);
  }
  function vasinho(x, y, z, p) { // vasinho com flor vermelha
    cil(0.05, 0.04, 0.1, VASO, x, y, z, p, 10);
    const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.06, 0), mat('#d12b2b', 0.6)); f.position.set(x, y + 0.17, z); p.add(f);
    cil(0.008, 0.008, 0.1, VERDE_F, x, y + 0.08, z, p, 4);
  }
  function sofa(x, z, rot, cor, larg = 2.2, mat_ = null) {
    const g = grupo(x, z, rot), m = mat_ || mat(cor, 0.85);
    caixaR(larg, 0.34, 0.85, m, 0, 0.1, 0, g, 0.08);
    caixaR(larg, 0.5, 0.2, m, 0, 0.44, -0.34, g, 0.08);
    for (const lx of [-1, 1]) caixaR(0.16, 0.46, 0.85, m, lx * (larg / 2 - 0.08), 0.1, 0, g, 0.05);
    for (const lx of [-1, 1]) caixa(0.06, 0.1, 0.06, PRETO, lx * (larg / 2 - 0.1), 0, 0.3, g, false);
    colisorR(x, z, larg, 0.9, rot);
    return g;
  }
  function assentosSofa(x, z, rot, larg, n = 2) { // posições onde sentar (olhando para onde o sofá aponta)
    const out = [], c = Math.cos(rot), s = Math.sin(rot);
    for (let i = 0; i < n; i++) { const o = (i - (n - 1) / 2) * (larg / n * 0.9); out.push({ x: x + c * o + s * 0.05, z: z - s * o + c * 0.05, rot, sentar: true }); }
    return out;
  }
  function pufe(x, z, m, r = 0.42) {
    const me = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 10), m); me.scale.set(1, 0.85, 1); me.position.set(x, r * 0.85, z); me.castShadow = true; me.receiveShadow = true; cena.add(me);
    colisor(x, z, r * 1.6, r * 1.6);
  }
  function monitorTela(cor, icone) {
    return canvasTex(256, 160, (g, w, h) => {
      g.fillStyle = '#06101f'; g.fillRect(0, 0, w, h);
      if (!cor) { g.fillStyle = '#0b1320'; g.fillRect(0, 0, w, h); return; }
      g.fillStyle = cor; g.fillRect(0, 0, w, 16);
      g.globalAlpha = 0.55; for (let i = 0; i < 6; i++) g.fillRect(14, 30 + i * 18, 40 + ((i * 53) % 150), 6);
      g.globalAlpha = 1; g.font = '54px sans-serif'; g.textAlign = 'center'; g.fillText(icone || '•', w - 56, h / 2 + 18);
    });
  }
  const telaMat = (cor, icone) => new THREE.MeshBasicMaterial({ map: monitorTela(cor, icone), toneMapped: false });
  const telaGenerica = (() => new THREE.MeshBasicMaterial({ map: canvasTex(256, 160, (g, w, h) => { g.fillStyle = '#10243a'; g.fillRect(0, 0, w, h); g.fillStyle = '#2d6d72'; g.fillRect(0, 0, w, 14); g.globalAlpha = 0.5; g.fillStyle = '#9bd'; for (let i = 0; i < 7; i++) g.fillRect(12, 28 + i * 16, 30 + ((i * 71) % 170), 5); }), toneMapped: false }))();

  // baia/mesa de trabalho: o agente senta em (x,z) olhando para `rot`; a mesa fica 0,8 m à frente
  function baia(x, z, rot, ag, { larg = 1.6, madeira = MAD, extraMon = false, divDir = true, divEsq = false } = {}) {
    const g = grupo(x, z, rot);
    const mesa = grupo(0, 0.8, 0, 0, g);
    caixaR(larg, 0.045, 0.78, madeira, 0, 0.72, 0, mesa, 0.015);
    for (const lx of [-1, 1]) caixa(0.04, 0.72, 0.62, PRETO, lx * (larg / 2 - 0.07), 0, 0, mesa);
    caixa(larg - 0.2, 0.4, 0.03, mat('#2a2018', 0.8), 0, 0.3, 0.3, mesa, false);                // painel frontal
    if (divDir) caixa(0.045, 0.52, 0.72, TEAL, larg / 2 + 0.065, 0.72, 0.02, mesa);              // divisória baixa verde-azulada
    if (divEsq) caixa(0.045, 0.52, 0.72, TEAL, -larg / 2 - 0.065, 0.72, 0.02, mesa);
    const mon = (mx, mrot, mm, w = 0.82, h = 0.5) => {
      const mg = grupo(mx, 0.08, mrot, 0, mesa);
      caixa(0.05, 0.2, 0.05, METAL, 0, 0.765, 0, mg); caixa(0.3, 0.012, 0.16, METAL, 0, 0.765, 0.02, mg, false);
      caixa(w + 0.05, h + 0.05, 0.03, PRETO, 0, 0.9, 0.03, mg);
      const t = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mm); t.rotation.y = Math.PI; t.position.set(0, 0.9 + (h + 0.05) / 2, 0.012); mg.add(t);
    };
    const mmat = ag ? telaMat(ag.cor, ag.icone) : telaMat(null);
    mon(0, 0, mmat);
    if (extraMon) { mon(-0.85, 0.35, telaGenerica, 0.7, 0.44); mon(0.85, -0.35, telaGenerica, 0.7, 0.44); }
    else mon(-0.62, 0.3, ag ? telaGenerica : telaMat(null), 0.5, 0.34);
    caixa(0.45, 0.012, 0.15, mat('#0b0d12', 0.6), 0.02, 0.765, -0.22, mesa, false);              // teclado
    cil(0.04, 0.04, 0.09, mat('#e8e2d6', 0.6), 0.55, 0.765, -0.1, mesa, 10);                     // caneca
    caixa(0.2, 0.012, 0.28, mat('#ece9e0', 0.8), -0.58, 0.765, -0.08, mesa, false);               // papéis
    const cad = grupo(0, 0, 0, 0, g);
    cil(0.05, 0.28, 0.06, PRETO, 0, 0.02, 0, cad, 5); cil(0.03, 0.03, 0.4, METAL, 0, 0.08, 0, cad, 8);
    caixaR(0.5, 0.08, 0.48, PRETO, 0, 0.46, 0, cad, 0.03);
    caixaR(0.46, 0.5, 0.07, PRETO, 0, 0.55, -0.25, cad, 0.03);
    if (ag) caixa(0.46, 0.05, 0.075, emissivo(ag.cor, 0.5), 0, 0.96, -0.25, cad, false);       // faixa na cor do agente
    colisorR(x + Math.sin(rot) * 0.8, z + Math.cos(rot) * 0.8, larg + 0.1, 0.8, rot);
    return g;
  }

  // ---------- redes de caminhos (para os personagens andarem) ----------
  const nos = [], viz = [];
  const no = (x, z) => { nos.push({ x, z }); viz.push([]); return nos.length - 1; };
  const lig = (a, b) => { viz[a].push(b); viz[b].push(a); };
  const cadeia = (...ids) => { for (let i = 0; i < ids.length - 1; i++) lig(ids[i], ids[i + 1]); };
  // corredor
  const K = {};
  for (const x of [-16, -14, -10, -7.4, -5, 0, 6, 9, 13, 15]) K[x] = no(x, 0);
  cadeia(K[-16], K[-14], K[-10], K[-7.4], K[-5], K[0], K[6], K[9], K[13], K[15]);
  // gerência
  const DG = no(-14, CZ0), G1 = no(-14, -3.3), G2 = no(-11.8, -5.6), G0 = no(-11.8, -11.3);
  cadeia(K[-14], DG, G1, G2, G0);
  // lounge
  const DL = no(-7.4, CZ0), L1 = no(-7.4, -3.0), L3 = no(-7.4, -8.9), L4 = no(-4.2, -8.9), L5 = no(0.9, -8.9), LO = no(1.7, -7.0), L6 = no(-3.6, -3.1);
  cadeia(K[-7.4], DL, L1, L3, L4, L5, LO); lig(L1, L6);
  // cozinha
  const DK = no(6, CZ0), CK1 = no(6, -3.3), KW = no(3.7, -4.3), KO = no(3.5, -7.0), KN = no(3.7, -10.2), KN2 = no(6, -10.2), KN3 = no(8.8, -10.2), KE = no(9.0, -4.3);
  cadeia(K[6], DK, CK1, KW, KO, KN, KN2, KN3); lig(CK1, KE); lig(LO, KO);
  // reunião
  const DR = no(13, CZ0), R1 = no(13, -3.4), R2 = no(13, -11);
  cadeia(K[13], DR, R1, R2);
  // recepção
  const DP = no(-10, CZ1), P1 = no(-10, 3.6), P3 = no(-10, 7.0), P4 = no(-10.5, 10.6), P5 = no(-15.5, 8.4), P6 = no(-12.5, 4.1);
  cadeia(K[-10], DP, P1, P3, P4); lig(P3, P5); lig(P1, P6);
  // salão: corredores entre as baias
  const W0 = no(-6.7, 2.9), W1 = no(-6.7, 7.85), W2 = no(-6.7, 12.3), RS = no(XR, 7.0), P2 = no(-9.2, 7.0);
  const EX = FIM_BAIAS + 0.9, E0 = no(EX, 2.9), E1 = no(EX, 7.85), E2 = no(EX, 12.3), EP = no(EX + 2.4, 7.85), EQ = no(EX + 2.4, 11.2);
  const SD1 = no(-5, CZ1), S1 = no(-5, 2.9), SD2 = no(9, CZ1), S5 = no(9, 2.9);
  lig(K[-5], SD1); lig(SD1, S1); lig(K[9], SD2); lig(SD2, S5);
  cadeia(W0, W1, W2); cadeia(E0, E1, E2); lig(E1, EP); lig(E2, EQ); lig(EP, EQ); cadeia(P3, P2, RS, W1);
  const linhaNos = { 2.9: [W0, S1, E0, S5], 7.85: [W1, E1], 12.3: [W2, E2] };
  const seatNo = {};
  const xsAssento = Array.from({ length: cols }, (_, c) => BX0 + c * PITCH);
  for (const [zl, def] of [[2.9, 0], [7.85, 1], [12.3, 2]]) for (const sx of xsAssento) { seatNo[`${zl}_${sx}`] = no(sx + 0.9, zl); linhaNos[zl].push(seatNo[`${zl}_${sx}`]); }
  for (const zl of Object.keys(linhaNos)) { const ids = linhaNos[zl].sort((a, b) => nos[a].x - nos[b].x); for (let i = 0; i < ids.length - 1; i++) lig(ids[i], ids[i + 1]); }

  function caminho(de, para) { // BFS entre dois nós → lista de pontos
    if (de === para) return [{ x: nos[de].x, z: nos[de].z }];
    const ant = new Map([[de, -1]]), fila = [de];
    while (fila.length) { const c = fila.shift(); if (c === para) break; for (const v of viz[c]) if (!ant.has(v)) { ant.set(v, c); fila.push(v); } }
    if (!ant.has(para)) return [{ x: nos[para].x, z: nos[para].z }];
    const r = []; for (let c = para; c !== -1; c = ant.get(c)) r.push({ x: nos[c].x, z: nos[c].z });
    return r.reverse();
  }
  const noMaisPerto = (x, z) => { let b = 0, bd = 1e9; nos.forEach((n, i) => { const d = Math.hypot(n.x - x, n.z - z); if (d < bd) { bd = d; b = i; } }); return b; };
  function rota(x, z, noOrigem, noDestino, destino) { // do ponto atual ao destino, passando pela rede
    const de = noOrigem == null ? noMaisPerto(x, z) : noOrigem;
    const pts = caminho(de, noDestino).map((q) => ({ x: q.x, z: q.z }));
    if (destino && destino.via) pts.push(...destino.via);
    if (destino) pts.push({ x: destino.x, z: destino.z });
    return pts;
  }

  // ---------- posições das baias (salão) ----------
  const salas = {};
  const LADOS = [{ z: 4.4, rot: 0, linha: 2.9 }, { z: 6.8, rot: Math.PI, linha: 7.85 }, { z: 8.8, rot: 0, linha: 7.85 }, { z: 11.2, rot: Math.PI, linha: 12.3 }];
  const mapaBaia = new Map();
  demais.forEach((ag, i) => {
    const side = LADOS[i % lados], col = Math.floor(i / lados), x = xsAssento[col];
    mapaBaia.set(`${i % lados}_${col}`, ag);
    const volta = side.rot === 0 ? -0.15 : 0.15;
    salas[ag.slug] = { zona: 'salao', baia: `Baia ${i + 1}`, assento: { x, z: side.z, rot: side.rot }, lado: { x: x + 0.9, z: side.z + volta }, no: seatNo[`${side.linha}_${x}`] };
    SALAS[ag.slug] = { nome: `Salão — baia ${i + 1}` };
  });
  // mesas do salão (ocupadas e livres)
  const BENCH = [{ zc: 5.6, a: 0, b: 1 }, { zc: 10.0, a: 2, b: 3 }];
  for (let c = 0; c < cols; c++) for (let s = 0; s < lados; s++) {
    const ag = mapaBaia.get(`${s}_${c}`) || null, L = LADOS[s];
    baia(xsAssento[c], L.z, L.rot, ag, { divDir: true, divEsq: c === 0 });
  }
  for (const b of BENCH) { // divisória central da bancada + faixa de luz
    const len = cols * PITCH + 0.2, cx = BX0 - 0.9 + len / 2 - 0.1;
    caixa(len, 0.46, 0.05, TEAL, cx, 0.72, b.zc, cena);
    caixa(len, 0.03, 0.06, TEAL_ESC, cx, 1.17, b.zc, cena, false);
  }

  // ---------- GERÊNCIA ----------
  { const gx = -13.5, gz = -11.4;
    salas[gerente.slug] = { zona: 'gerencia', baia: 'Sala da Gerência', gerente: true, assento: { x: gx, z: gz, rot: 0 }, lado: { x: -11.9, z: gz }, no: G0 };
    SALAS[gerente.slug] = { nome: 'Sala da Gerência' };
    baia(gx, gz, 0, gerente, { larg: 2.3, madeira: mat('#7a4a28', 0.5), extraMon: true, divDir: false });
    // cadeiras de visita e mesa de apoio
    for (const vx of [-14.6, -12.4]) { const g = grupo(vx, -8.9, Math.PI); caixaR(0.5, 0.08, 0.48, mat('#3a3226', 0.8), 0, 0.46, 0, g, 0.03); caixaR(0.46, 0.45, 0.07, mat('#3a3226', 0.8), 0, 0.54, -0.25, g, 0.03); cil(0.03, 0.03, 0.4, METAL, 0, 0.06, 0, g, 8); colisor(vx, -8.9, 0.55, 0.55); }
    tapete(-13.5, -8.3, 4.6, 3.2, '#3b1219', '#c9975a');
    // estante cúbica de livros (parede norte)
    { const g = grupo(-17.0, -12.6); caixa(2.6, 1.9, 0.38, mat('#2d2018', 0.7), 0, 0, 0, g);
      for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) { caixa(0.62, 0.45, 0.4, mat('#b88a58', 0.7), -0.98 + i * 0.65, 0.05 + j * 0.62, 0.02, g, false);
        for (let k = 0; k < 4; k++) caixa(0.07, 0.3 + (k % 2) * 0.05, 0.22, mat(['#9a2c2c', '#2d5a7a', '#c9a33a', '#3f7a5a'][(i + j + k) % 4], 0.8), -1.14 + i * 0.65 + k * 0.1, 0.1 + j * 0.62, 0.05, g, false); }
      colisor(-17.0, -12.6, 2.6, 0.4); }
    // globo no canto da mesa, troféu, luminária
    { const gb = grupo(-12.2, -10.2); cil(0.1, 0.1, 0.04, PRETO, 0, 0.765, 0, gb, 12); cil(0.015, 0.015, 0.18, METAL, 0, 0.8, 0, gb, 6);
      const es = new THREE.Mesh(new THREE.SphereGeometry(0.15, 18, 12), mat('#2b6aa8', 0.6)); es.position.set(0, 1.08, 0); es.castShadow = true; gb.add(es);
      const co = new THREE.Mesh(new THREE.IcosahedronGeometry(0.152, 1), mat('#58a36c', 0.8)); co.scale.set(0.92, 0.5, 0.92); co.position.set(0, 1.1, 0); gb.add(co);
      es.userData.fixo = co.userData.fixo = true; animados.push((t) => { es.rotation.y = t * 0.3; co.rotation.y = t * 0.3; }); }
    { const tr = grupo(-15.2, -11.6, 0, 0.77); cil(0.07, 0.07, 0.03, PRETO, 0, 0, 0, tr, 10); cil(0.02, 0.02, 0.16, mat('#d8b13a', 0.3, 0.9), 0, 0.03, 0, tr, 6); cil(0.1, 0.04, 0.16, mat('#d8b13a', 0.3, 0.9), 0, 0.19, 0, tr, 12); }
    { const lm = grupo(-12.0, -11.9, 0, 0.77); cil(0.08, 0.08, 0.02, PRETO, 0, 0, 0, lm, 10); cil(0.01, 0.01, 0.3, METAL, 0, 0.02, 0, lm, 5);
      const sh = new THREE.Mesh(new THREE.ConeGeometry(0.11, 0.14, 12, 1, true), emissivo('#ffcf8a', 1.6)); sh.position.set(0, 0.38, 0); sh.material.side = THREE.DoubleSide; lm.add(sh); }
    // flip-chart com gráfico
    { const fc = grupo(-9.6, -6.0, -Math.PI / 2 + 0.35);
      for (const lx of [-0.4, 0.4]) cil(0.015, 0.015, 1.8, METAL, lx, 0, 0.1, fc, 5);
      cil(0.015, 0.015, 1.0, METAL, 0, 0, -0.1, fc, 5);
      caixa(0.95, 1.25, 0.04, BRANCO, 0, 0.7, 0, fc);
      const q = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 1.1), new THREE.MeshBasicMaterial({ map: texQuadroGrafico(), toneMapped: false })); q.position.set(0, 1.32, 0.025); fc.add(q);
      colisor(-9.6, -6.0, 1.0, 0.8); }
    // quadro de gráfico na parede norte + plantas + luminária de piso + sofá curto
    { const qd = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.0), new THREE.MeshBasicMaterial({ map: texQuadroGrafico(), toneMapped: false })); qd.position.set(-10.8, 1.7, Z0 + 0.16); cena.add(qd); caixa(1.58, 1.08, 0.05, MAD_ESC, -10.8, 1.16, Z0 + 0.12, cena, false); }
    planta(-19.0, -12.0, 1.3); planta(-9.2, -12.2, 1.2); planta(-19.0, -2.4, 1.2); planta(-9.2, -2.4, 1.1);
    { const lp = grupo(-9.4, -9.5); cil(0.18, 0.18, 0.03, PRETO, 0, 0, 0, lp, 12); cil(0.015, 0.015, 1.5, METAL, 0, 0.03, 0, lp, 6); const sh = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.28, 14, 1, true), emissivo('#ffd493', 1.5)); sh.material.side = THREE.DoubleSide; sh.position.set(0, 1.62, 0); lp.add(sh); colisor(-9.4, -9.5, 0.4, 0.4); }
    sofa(-17.2, -3.3, Math.PI, '#6a3c2a', 2.4, mat('#4a2a22', 0.85));
    caixaR(1.1, 0.4, 0.6, MAD, -17.2, 0, -4.7, cena, 0.03); colisor(-17.2, -4.7, 1.1, 0.6);
    // TV de 100" do Segundo Cérebro (parede oeste)
    var telaCerebro = (() => {
      const canvas = document.createElement('canvas'); canvas.width = 1280; canvas.height = 720;
      const textura = new THREE.CanvasTexture(canvas); textura.colorSpace = THREE.SRGBColorSpace; textura.anisotropy = 8;
      const W = 2.21, H = 1.245, y = 1.75;
      const g = grupo(X0 + 0.16, -7.2, Math.PI / 2); // virada para +x
      caixa(W + 0.1, H + 0.1, 0.07, PRETO, 0, y - (H + 0.1) / 2, 0.04, g, false);
      const tela = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: textura, toneMapped: false }));
      tela.position.set(0, y, 0.085); g.add(tela);
      caixa(W + 0.12, 0.03, 0.09, emissivo('#a78bfa', 1.2), 0, y + H / 2 + 0.05, 0.04, g, false);
      caixa(1.8, 0.5, 0.34, MAD_ESC, 0, 0, 0.24, g); // aparador sob a TV
      return { canvas, textura };
    })();
  }

  // ---------- RECEPÇÃO ----------
  { // placa grande "AGÊNCIA IA DREAM" na parede do corredor (face sul)
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 1.3), new THREE.MeshBasicMaterial({ map: texPlaca('AGÊNCIA IA DREAM', 'RECEPÇÃO'), toneMapped: false }));
    pl.position.set(-14.5, 1.75, CZ1 + 0.1); cena.add(pl);
    caixa(5.4, 1.5, 0.06, MAD_ESC, -14.5, 1.0, CZ1 + 0.06, cena, false);
    // balcão em L com tampo claro
    const b = grupo(-15.6, 5.7);
    caixaR(4.4, 1.05, 0.8, MAD, 0, 0, 0, b, 0.05); caixaR(4.6, 0.06, 1.0, MAD_CL, 0, 1.05, 0, b, 0.02);
    caixaR(0.8, 1.05, 2.0, MAD, 1.8, 0, -1.4, b, 0.05); caixaR(1.0, 0.06, 2.2, MAD_CL, 1.8, 1.05, -1.4, b, 0.02);
    const placaB = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.28), new THREE.MeshBasicMaterial({ map: texPlaca('RECEPCIONISTA', ''), toneMapped: false })); placaB.position.set(-0.4, 0.62, 0.41); b.add(placaB);
    caixa(0.7, 0.04, 0.4, PRETO, -0.8, 1.11, -0.05, b); caixa(0.04, 0.26, 0.04, METAL, -0.8, 1.15, -0.05, b);
    const tm = new THREE.Mesh(new THREE.PlaneGeometry(0.56, 0.34), telaGenerica); tm.position.set(-0.8, 1.55, -0.02); tm.rotation.y = Math.PI; b.add(tm);
    caixa(0.62, 0.38, 0.03, PRETO, -0.8, 1.38, -0.04, b);
    vasinho(1.1, 1.11, 0.0, b); vasinho(1.8, 1.11, -2.0, b);
    cil(0.06, 0.06, 0.05, METAL, 0.3, 1.11, 0.05, b, 12);
    colisor(-15.6, 5.7, 4.6, 1.0); colisor(-13.8, 4.3, 1.0, 2.2);
    // cadeiras de espera, sofá, mesinha, plantas, tapete
    for (const px of [-12.5, -10.9]) { const g = grupo(px, 4.1, 0.4); caixaR(0.7, 0.35, 0.7, mat('#7a1f2a', 0.8), 0, 0.12, 0, g, 0.1); caixaR(0.7, 0.5, 0.18, mat('#7a1f2a', 0.8), 0, 0.4, -0.3, g, 0.08); colisor(px, 4.1, 0.8, 0.8); }
    sofa(-18.9, 10.6, Math.PI / 2, '#5a3a24', 2.6, mat('#6b4a32', 0.85));
    tapete(-16.2, 10.4, 4.0, 3.0, '#d9c4a0', '#7a1f2a');
    planta(-19.0, 3.0, 1.4); planta(-9.0, 12.2, 1.3); planta(-9.0, 3.0, 1.2); planta(-19.0, 12.2, 1.2); planta(-12.2, 12.4, 1.0);
    // luminárias pendentes
    for (const [x, z] of [[-17.5, 5.7], [-14.0, 5.7]]) pendente(x, z, '#ffc77a');
  }
  // luminária pendente (cúpula emissiva + haste até o topo da parede)
  function pendente(x, z, cor, y = 2.0, r = 0.3) {
    cil(0.008, 0.008, ALT - y, PRETO, x, y, z, cena, 4);
    const cup = new THREE.Mesh(new THREE.ConeGeometry(r, r * 0.8, 18, 1, true), new THREE.MeshStandardMaterial({ color: '#241a14', roughness: 0.6, side: THREE.DoubleSide, emissive: cor, emissiveIntensity: 0.0 }));
    cup.position.set(x, y - r * 0.4, z); cena.add(cup);
    const bulbo = new THREE.Mesh(new THREE.SphereGeometry(r * 0.35, 12, 8), emissivo(cor, 2.6)); bulbo.position.set(x, y - r * 0.55, z); cena.add(bulbo);
    pool(x, z, r * 9, 0.34);
  }

  // ---------- LOUNGE ----------
  const pois = [];
  { // 2 mesas de sinuca
    const sinuca = (x, z) => {
      const g = grupo(x, z);
      caixaR(2.7, 0.14, 1.5, mat('#4a2a18', 0.5), 0, 0.72, 0, g, 0.03);
      caixa(2.3, 0.04, 1.1, mat('#1f7a46', 0.95), 0, 0.86, 0, g, false);
      for (const [lx, lz] of [[-1.2, -0.62], [1.2, -0.62], [-1.2, 0.62], [1.2, 0.62]]) cil(0.09, 0.09, 0.72, mat('#4a2a18', 0.5), lx, 0, lz, g, 8);
      for (const [lx, lz] of [[-1.2, -0.55], [1.2, -0.55], [-1.2, 0.55], [1.2, 0.55], [0, -0.55], [0, 0.55]]) cil(0.06, 0.06, 0.02, PRETO, lx, 0.88, lz, g, 10);
      const cores = ['#f5f5f5', '#d2252b', '#2b4bd0', '#f0c020', '#222', '#e0702a'];
      cores.forEach((c, i) => { const bl = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), mat(c, 0.3)); bl.position.set(0.3 + (i % 3) * 0.08 + Math.floor(i / 3) * 0.05, 0.915, (i - 2.5) * 0.06); g.add(bl); });
      caixa(1.5, 0.015, 0.015, mat('#c9a066', 0.5), -0.3, 0.9, 0.35, g, false);
      pendente(x, z, '#ffd9a0', 1.9, 0.25); pendente(x + 0.5, z, '#ffd9a0', 1.9, 0.25);
      colisor(x, z, 2.7, 1.5);
    };
    sinuca(-4.2, -10.8); sinuca(-4.2, -7.0);
    // pebolim
    const pb = grupo(-0.2, -11.0);
    caixaR(1.4, 0.16, 0.75, mat('#2c6b8a', 0.6), 0, 0.72, 0, pb, 0.03);
    caixa(1.3, 0.03, 0.65, mat('#2a8a4a', 0.9), 0, 0.88, 0, pb, false);
    for (const lx of [-0.45, -0.15, 0.15, 0.45]) { caixa(0.025, 0.025, 0.95, METAL, lx, 0.98, 0, pb, false); for (const lz of [-0.18, 0, 0.18]) caixa(0.05, 0.12, 0.05, lx < 0 ? mat('#d2252b') : mat('#f0c020'), lx, 0.9, lz, pb, false); }
    for (const lz of [-0.1, 0.1]) { cil(0.03, 0.03, 0.12, PRETO, -0.78, 0.92, lz, pb, 6); cil(0.03, 0.03, 0.12, PRETO, 0.78, 0.92, lz, pb, 6); }
    for (const [lx, lz] of [[-0.62, -0.3], [0.62, -0.3], [-0.62, 0.3], [0.62, 0.3]]) caixa(0.07, 0.72, 0.07, PRETO, lx, 0, lz, pb);
    colisor(-0.2, -11.0, 1.4, 0.75);
    // sofás + tapete azul + pufes laranja/vermelho + tapete vermelho
    tapete(-4.9, -3.7, 4.8, 2.8, '#2a4a8a', '#c9a066');
    sofa(-4.9, -2.45, Math.PI, '#8a3a2a', 2.7, mat('#7a3524', 0.85));
    caixaR(1.1, 0.34, 0.6, MAD, -4.9, 0, -3.8, cena, 0.04); colisor(-4.9, -3.8, 1.1, 0.6);
    planta(-7.9, -5.2, 1.3);
    pufe(-6.2, -4.4, LARANJA); pufe(-3.4, -4.6, VERMELHO, 0.38);
    tapete(0.6, -5.2, 3.2, 3.2, '#9c2a2a', '#e0a060');
    pufe(-0.3, -5.9, LARANJA, 0.46); pufe(1.3, -4.4, VERMELHO, 0.46); pufe(0.9, -6.3, mat('#e8943a', 0.9), 0.4);
    sofa(1.85, -2.9, -Math.PI / 2 + 0.0, '#2b5a7a', 1.7, mat('#2d5d74', 0.85));
    planta(-8.0, -12.4, 1.4); planta(2.0, -12.4, 1.3); planta(-8.0, -1.9, 1.2); planta(2.0, -2.0, 1.1);
    pendente(-4.9, -3.4, '#ffbf7a', 2.0, 0.34); pendente(0.6, -5.2, '#ff9d5c', 2.0, 0.34); pendente(-0.2, -11.0, '#ffd9a0', 1.9, 0.25);
    // pontos de interesse do lounge
    pois.push({ x: -4.2, z: -9.4, rot: Math.PI, nome: 'sinuca', no: L4 }, { x: -4.2, z: -8.5, rot: 0, nome: 'sinuca', no: L4 },
      { x: -5.9, z: -10.8, rot: Math.PI / 2, nome: 'sinuca', no: L3 }, { x: -2.5, z: -7.0, rot: -Math.PI / 2, nome: 'sinuca', no: L4, via: [{ x: -2.4, z: -8.9 }] },
      { x: -0.2, z: -10.1, rot: Math.PI, nome: 'pebolim', no: L5 }, { x: 0.85, z: -11.0, rot: -Math.PI / 2, nome: 'pebolim', no: L5 });
    for (const s of assentosSofa(-4.9, -2.45, Math.PI, 2.7, 3)) pois.push({ ...s, no: L6, via: [{ x: s.x, z: -3.15 }] });
    pois.push({ x: -6.2, z: -4.4, rot: 0.8, sentar: true, no: L1, nome: 'pufe' }, { x: -0.3, z: -5.9, rot: -0.6, sentar: true, no: L5, nome: 'pufe', via: [{ x: 0.9, z: -7.2 }] }, { x: 1.3, z: -4.4, rot: 2.4, sentar: true, no: LO, nome: 'pufe' });
  }

  // ---------- COZINHA ----------
  { // ilha central com bancos
    const il = grupo(6.3, -6.4);
    caixaR(3.2, 0.9, 1.1, BRANCO, 0, 0, 0, il, 0.04); caixaR(3.4, 0.06, 1.3, mat('#3a3e46', 0.35, 0.2), 0, 0.9, 0, il, 0.02);
    cil(0.1, 0.1, 0.02, METAL, -0.8, 0.96, 0, il, 12); vasinho(0.9, 0.96, 0.1, il);
    caixa(0.4, 0.05, 0.3, mat('#e9e0cc', 0.7), 0.1, 0.96, 0.15, il, false);
    colisor(6.3, -6.4, 3.4, 1.3);
    for (const bx of [-1.0, 0, 1.0]) { const bn = grupo(6.3 + bx, -5.4, 0, 0); cil(0.17, 0.17, 0.04, mat('#c9a066', 0.5), 0, 0.5, 0, bn, 14); cil(0.02, 0.02, 0.5, METAL, 0, 0, 0, bn, 6); cil(0.16, 0.16, 0.02, METAL, 0, 0, 0, bn, 12); colisor(6.3 + bx, -5.4, 0.4, 0.4); }
    // armários brancos + bancada ao longo da parede norte
    const arm = (x0, x1) => { caixaR(x1 - x0, 0.9, 0.65, BRANCO, (x0 + x1) / 2, 0, Z0 + 0.35, cena, 0.02); caixaR(x1 - x0 + 0.04, 0.05, 0.72, mat('#3a3e46', 0.35, 0.2), (x0 + x1) / 2, 0.9, Z0 + 0.36, cena, 0.01);
      caixaR(x1 - x0, 0.8, 0.38, BRANCO, (x0 + x1) / 2, 1.55, Z0 + 0.22, cena, 0.02); colisor((x0 + x1) / 2, Z0 + 0.35, x1 - x0, 0.7); };
    arm(2.8, 8.4);
    // pia, cafeteira, micro-ondas
    cil(0.3, 0.3, 0.02, METAL, 4.2, 0.93, Z0 + 0.38, cena, 16); cil(0.02, 0.02, 0.3, METAL, 4.2, 0.95, Z0 + 0.12, cena, 6);
    caixaR(0.34, 0.4, 0.3, PRETO, 6.0, 0.95, Z0 + 0.3, cena, 0.03); caixa(0.36, 0.05, 0.3, emissivo('#ff7a30', 1.4), 6.0, 1.0, Z0 + 0.45, cena, false);
    caixaR(0.5, 0.3, 0.38, mat('#cfd2d6', 0.4, 0.5), 7.3, 0.95, Z0 + 0.3, cena, 0.03);
    // geladeira vermelha
    caixaR(0.95, 2.0, 0.8, mat('#b3262c', 0.35, 0.3), 9.3, 0, Z0 + 0.45, cena, 0.05); caixa(0.9, 0.02, 0.01, PRETO, 9.3, 1.25, Z0 + 0.86, cena, false); cil(0.02, 0.02, 0.6, METAL, 8.95, 1.3, Z0 + 0.88, cena, 6); cil(0.02, 0.02, 0.5, METAL, 8.95, 0.6, Z0 + 0.88, cena, 6); colisor(9.3, Z0 + 0.45, 0.95, 0.8);
    // quadro de avisos na parede leste (cozinha|reunião) e bebedouro
    { const av = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 1.1), new THREE.MeshBasicMaterial({ map: texAvisos(), toneMapped: false })); av.position.set(XC - 0.1, 1.6, -4.2); av.rotation.y = -Math.PI / 2; cena.add(av); caixa(0.05, 1.2, 1.6, MAD_ESC, XC - 0.06, 1.0, -4.2, cena, false); }
    // mesa com lixeira e planta
    planta(9.4, -2.1, 1.2); planta(3.0, -2.0, 1.1);
    cil(0.2, 0.17, 0.5, mat('#222', 0.6), 3.2, 0, -12.2, cena, 12);
    pendente(6.3, -6.4, '#ffd9a0', 2.0, 0.3); pendente(5.3, -6.4, '#ffd9a0', 2.0, 0.3); pendente(7.3, -6.4, '#ffd9a0', 2.0, 0.3);
    pois.push({ x: 5.0, z: -11.5, rot: Math.PI, nome: 'café', no: KN2 }, { x: 8.7, z: -11.4, rot: Math.PI, nome: 'geladeira', no: KN3 },
      { x: 6.3 - 1.0, z: -5.4, rot: Math.PI, sentar: true, no: KW, via: [{ x: 4.4, z: -4.3 }], nome: 'banco' }, { x: 7.3, z: -5.4, rot: Math.PI, sentar: true, no: CK1, via: [{ x: 7.3, z: -4.3 }], nome: 'banco' },
      { x: 4.3, z: -9.0, rot: 0.6, nome: 'conversa', no: KN }, { x: 8.2, z: -8.5, rot: -2.2, nome: 'conversa', no: KN3 });
  }

  // ---------- SALA DE REUNIÃO ----------
  { const mr = grupo(13, -7.0);
    caixaR(1.4, 0.06, 4.6, MAD, 0, 0.74, 0, mr, 0.03); for (const z of [-1.6, 1.6]) caixa(0.8, 0.72, 0.1, PRETO, 0, 0, z, mr);
    colisor(13, -7.0, 1.5, 4.7);
    for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const cx = 13 + s * 1.0, cz = -7 - 1.7 + i * 1.13; const g = grupo(cx, cz, -s * Math.PI / 2); caixaR(0.5, 0.08, 0.48, PRETO, 0, 0.46, 0, g, 0.03); caixaR(0.46, 0.5, 0.07, PRETO, 0, 0.55, -0.25, g, 0.03); cil(0.03, 0.03, 0.4, METAL, 0, 0.05, 0, g, 6); colisor(cx, cz, 0.5, 0.5); }
    const tv = grupo(XC + 0.1, -9.0, Math.PI / 2 + Math.PI, 0); // TV na parede cozinha|reunião
    caixa(2.0, 1.2, 0.06, PRETO, 0, 0.9, 0.0, tv, false);
    const tl = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 1.1), new THREE.MeshBasicMaterial({ map: texRelatorio(), toneMapped: false })); tl.position.set(0, 1.5, 0.035); tv.add(tl);
    tv.position.set(XC + 0.08, 0, -10.2); tv.rotation.y = Math.PI / 2;
    // quadro branco na parede leste e plantas
    caixa(0.05, 1.1, 2.2, BRANCO, X1 - 0.35, 1.0, -7.0, cena, false); caixa(0.06, 1.2, 2.3, PRETO, X1 - 0.38, 0.95, -7.0, cena, false);
    planta(X1 - 0.6, -12.2, 1.3); planta(X1 - 0.6, -2.4, 1.2); planta(XC + 0.6, -2.4, 1.1);
    pendente(13, -8.4, '#ffe0b0', 2.0, 0.3); pendente(13, -5.6, '#ffe0b0', 2.0, 0.3);
    pois.push({ x: 14.6, z: -8.0, rot: -Math.PI / 2, sentar: true, no: R1, nome: 'reunião', via: [{ x: 14.9, z: -3.4 }] });
  }

  // ---------- SALÃO: apoio (telão, impressoras, bebedouro, caixas, plantas) ----------
  { // telão "RELATÓRIO DO PROJETO" em pedestal
    const tp = grupo(EX + 3.2, 3.4);
    caixa(3.8, 2.2, 0.08, PRETO, 0, 0.55, 0, tp);
    const tl = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 2.02), new THREE.MeshBasicMaterial({ map: texRelatorio(), toneMapped: false })); tl.position.set(0, 1.66, 0.045); tp.add(tl);
    for (const lx of [-1.4, 1.4]) caixa(0.12, 0.6, 0.5, PRETO, lx, 0, 0.1, tp);
    colisor(EX + 3.2, 3.4, 3.8, 0.5);
    // impressoras sobre armário
    const ar = grupo(EX + 3.2, 12.4);
    caixaR(3.4, 0.85, 0.7, mat('#d6cfc0', 0.7), 0, 0, 0, ar, 0.03);
    for (const px of [-0.9, 0.5]) { caixaR(0.8, 0.42, 0.6, BRANCO, px, 0.85, 0, ar, 0.04); caixa(0.5, 0.04, 0.3, mat('#e6e0d0', 0.8), px, 1.27, 0.05, ar, false); caixa(0.12, 0.04, 0.12, emissivo('#38bdf8', 1.6), px + 0.25, 1.1, 0.31, ar, false); }
    caixa(0.6, 0.05, 0.4, mat('#e8d9b4', 0.9), 1.3, 0.85, 0, ar);
    colisor(EX + 3.2, 12.4, 3.4, 0.7);
    // bebedouro
    const bd = grupo(EX + 5.6, 12.4);
    caixaR(0.4, 1.0, 0.4, BRANCO, 0, 0, 0, bd, 0.03); cil(0.14, 0.14, 0.42, mat('#7fc4ee', 0.2, 0, { transparent: true, opacity: 0.7 }), 0, 1.0, 0, bd, 14); caixa(0.12, 0.02, 0.1, emissivo('#38bdf8', 1.5), 0, 0.82, 0.21, bd, false);
    colisor(EX + 5.6, 12.4, 0.45, 0.45);
    // caixas de papelão
    const cx = mat('#b58c5a', 0.9);
    for (const [x, z, s, r] of [[X1 - 1.0, 11.8, 0.8, 0.2], [X1 - 1.0, 11.8, 0.62, -0.3, 0.8], [X1 - 2.0, 12.2, 0.7, 0.1], [X1 - 1.3, 9.6, 0.55, 0.4]]) { const c = caixaR(s, s * 0.8, s, cx, x, 0, z, cena, 0.02); c.rotation.y = r; }
    caixaR(0.6, 0.5, 0.6, cx, X1 - 1.0, 0.64, 11.8, cena, 0.02);
    colisor(X1 - 1.3, 11.5, 2.4, 2.0);
    // arquivos / estante baixa na parede leste
    caixa(0.5, 1.4, 3.4, mat('#cfc8b8', 0.8), X1 - 0.35, 0, 6.8, cena); for (let i = 0; i < 4; i++) caixa(0.02, 0.28, 0.7, mat('#4a4f58', 0.6), X1 - 0.6, 0.15 + (i % 2) * 0.55, 5.4 + i * 0.7, cena, false);
    colisor(X1 - 0.35, 6.8, 0.5, 3.4);
    planta(X1 - 0.7, 2.4, 1.4); planta(X1 - 0.7, 4.8, 1.2); planta(EX + 0.4, 2.2, 1.2); planta(-7.65, 12.3, 1.1); planta(-7.65, 2.3, 1.1);
    for (const px of [-2, 2, 6]) for (const pz of [4.0, 9.0]) pendente(px, pz + 0.5, '#fff0d0', 2.1, 0.3);
    pois.push({ x: EX + 3.2, z: 11.5, rot: Math.PI, nome: 'impressora', no: EQ }, { x: EX + 5.6, z: 11.5, rot: Math.PI, nome: 'bebedouro', no: EQ }, { x: EX + 3.2, z: 4.8, rot: 0, nome: 'telão', no: EP },
      { x: EX + 1.6, z: 5.0, rot: -0.3, nome: 'telão', no: EP });

    // cantinho de reunião rápida (mesa redonda + cadeiras), quadro branco e puffs
    { const mx = EX + 6.8, mz = 8.0;
      cil(0.9, 0.9, 0.05, MAD_CL, mx, 0.72, mz, cena, 28); cil(0.08, 0.1, 0.72, PRETO, mx, 0, mz, cena, 10); cil(0.4, 0.4, 0.03, PRETO, mx, 0, mz, cena, 16);
      colisor(mx, mz, 1.9, 1.9);
      for (let i = 0; i < 4; i++) { const a = i * Math.PI / 2 + 0.4, cx2 = mx + Math.cos(a) * 1.25, cz2 = mz + Math.sin(a) * 1.25; const g = grupo(cx2, cz2, -a + Math.PI / 2 + Math.PI); caixaR(0.5, 0.08, 0.48, TEAL, 0, 0.46, 0, g, 0.03); caixaR(0.46, 0.5, 0.07, TEAL, 0, 0.55, -0.25, g, 0.03); cil(0.03, 0.03, 0.4, METAL, 0, 0.05, 0, g, 6); colisor(cx2, cz2, 0.5, 0.5); }
      vasinho(mx + 0.2, 0.77, mz, cena); pendente(mx, mz, '#fff0d0', 2.0, 0.4); pool(mx, mz, 4, 0.3);
      const qb = grupo(mx, 4.3, 0); for (const lx of [-0.55, 0.55]) cil(0.015, 0.015, 1.7, METAL, lx, 0, 0, qb, 5);
      caixa(1.5, 1.0, 0.04, BRANCO, 0, 0.8, 0, qb); const qq = new THREE.Mesh(new THREE.PlaneGeometry(1.35, 0.85), new THREE.MeshBasicMaterial({ map: texQuadroGrafico(), toneMapped: false })); qq.position.set(0, 1.3, 0.025); qb.add(qq); colisor(mx, 4.3, 1.6, 0.4);
      pufe(EX + 3.4, 6.4, LARANJA, 0.4); pufe(EX + 4.4, 6.9, VERMELHO, 0.4); pufe(EX + 3.7, 7.7, mat('#e8943a', 0.9), 0.38);
      pois.push({ x: EX + 3.4, z: 6.4, rot: 2.6, sentar: true, nome: 'pufe', no: EP }, { x: EX + 3.7, z: 7.7, rot: 3.6, sentar: true, nome: 'pufe', no: EP }); }
    // spots de luz sobre as bancadas
    pool(0, 5.6, 7, 0.3); pool(0, 10.0, 7, 0.3); pool(EX + 3, 8, 6, 0.28);
  }
  // corredor: plantas, bancos, luminárias
  planta(-19.0, 0.9, 1.1); planta(15.0, -0.9, 1.1); planta(-1.5, -0.95, 0.9); planta(3.5, 0.95, 0.9);
  for (const x of [-12, -2, 4, 11]) pool(x, 0, 3.2, 0.25);
  pois.push({ x: -1.5, z: 0.0, rot: Math.PI / 2, nome: 'corredor', no: K[0] }, { x: 3.0, z: 0.0, rot: -Math.PI / 2, nome: 'corredor', no: K[0] });
  // recepção: pontos de espera
  pois.push({ x: -15.5, z: 7.1, rot: Math.PI, nome: 'recepção', no: P5 }, { x: -11.8, z: 6.6, rot: -2.2, nome: 'recepção', no: P3 });
  for (const s of assentosSofa(-18.9, 10.6, Math.PI / 2, 2.6, 2)) pois.push({ ...s, no: P4, via: [{ x: -16.5, z: s.z }], nome: 'sofá' });
  // luz falsa nas áreas de lounge/cozinha/recepção/gerência
  pool(-4.5, -9, 7, 0.34); pool(0.6, -5.2, 4.5, 0.3); pool(6.3, -6.4, 6, 0.34); pool(-14, 6, 7, 0.34); pool(-13.5, -8, 7, 0.3); pool(13, -7, 5, 0.26); pool(-14, 4.0, 5, 0.2);

  // ---------- entrada: marquise ----------
  { const mq = grupo(-14, Z1 + 1.6);
    caixa(5.6, 0.1, 3.6, mat('#9fb4c2', 0.2, 0.2, { transparent: true, opacity: 0.28, depthWrite: false }), 0, 2.85, 0, mq, false);
    caixa(5.7, 0.08, 0.1, QUADRO, 0, 2.85, 1.75, mq, false); caixa(5.7, 0.08, 0.1, QUADRO, 0, 2.85, -1.75, mq, false);
    for (const lx of [-2.8, 2.8]) caixa(0.08, 0.08, 3.6, QUADRO, lx, 2.85, 0, mq, false);
    
    for (const lx of [-2.6, 2.6]) cil(0.09, 0.09, 2.85, PRETO, lx, 0, 1.55, mq, 8);
    const pl = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 0.4), new THREE.MeshBasicMaterial({ map: texPlaca('AGÊNCIA IA DREAM', ''), toneMapped: false })); pl.position.set(0, 3.15, 1.8); mq.add(pl);
    pool(-14, Z1 + 2.0, 5, 0.6); }
  pois.push({ x: -14, z: 8.6, rot: Math.PI, nome: 'entrada', no: P5 });

  // ---------- luzes ----------
  const hemi = new THREE.HemisphereLight(0xcdb28e, 0x4a3020, 0.8); cena.add(hemi);
  const sol = new THREE.DirectionalLight(0xffdcb0, 1.5);
  sol.position.set(-6, 40, 14); sol.target.position.set(-2, 0, 0); cena.add(sol.target);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, { left: -24, right: 24, top: 20, bottom: -20, near: 5, far: 80 });
  sol.shadow.bias = -0.0005; sol.shadow.normalBias = 0.03; sol.shadow.radius = 4; cena.add(sol);
  // poucas luzes de verdade (sem sombra), uma por zona
  const pontos = [[-13.5, -7, 30], [-4.5, -8.5, 30], [0.5, -4.5, 22], [6.3, -6.5, 22], [13, -7, 20], [-14, 6, 32], [-2, 7.5, 32], [9, 8, 28]];
  for (const [x, z, k] of pontos) { const l = new THREE.PointLight(0xffb468, k, 13, 2); l.position.set(x, 2.5, z); l.userData.k = k; cena.add(l); luzesPonto.push(l); }

  // ---------- noite / dia ----------
  function definirNoite(noite) {
    cena.background.copy(noite ? ceuNoite : ceuDia);
    cena.fog.color.copy(noite ? ceuNoite : ceuDia);
    hemi.intensity = noite ? 0.8 : 1.2; hemi.color.set(noite ? 0xcdb28e : 0xdbe9ff);
    sol.intensity = noite ? 1.5 : 2.4; sol.color.set(noite ? 0xffdcb0 : 0xffffff);
    gramaM.color.set(noite ? '#ffffff' : '#9fc58a');
    for (const m of neon) {
      if (m.userData._k == null) m.userData._k = m.emissiveIntensity;
      m.emissiveIntensity = m.userData.janela ? (noite ? 1.2 : 0.2) : (noite ? m.userData._k : m.userData._k * 0.5);
    }
    for (const l of luzesPonto) l.intensity = noite ? l.userData.k : l.userData.k * 0.35;
    for (const p of pools) p.material.opacity = noite ? p.userData.op : 0;
    for (const v of vidroMats) v.opacity = 1;
  }
  definirNoite(true);
  fundirEstaticos();


  // ---------- desempenho: funde as peças fixas que usam o mesmo material (menos chamadas de desenho) ----------
  function fundirEstaticos() {
    cena.updateMatrixWorld(true);
    const gruposParede = new Set(paredes.map((p) => p.g));
    const porChave = new Map(), antigos = [];
    cena.traverse((o) => {
      if (!o.isMesh || o.isInstancedMesh || o.userData.fixo || Array.isArray(o.material) || o.material.transparent || o.material.isMeshBasicMaterial && o.material.map === GLOW) return;
      for (let p = o.parent; p && p !== cena; p = p.parent) if (gruposParede.has(p)) return;
      const chave = o.material.uuid + (o.castShadow ? 'c' : 'n');
      if (!porChave.has(chave)) porChave.set(chave, { material: o.material, cast: o.castShadow, geos: [] });
      let g = o.geometry.clone(); if (g.index) g = g.toNonIndexed();
      g.applyMatrix4(o.matrixWorld);
      for (const nome of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(nome)) g.deleteAttribute(nome);
      if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
      porChave.get(chave).geos.push(g); antigos.push(o);
    });
    for (const o of antigos) { o.parent.remove(o); o.geometry.dispose(); }
    for (const { material, cast, geos } of porChave.values()) {
      const me = new THREE.Mesh(mergeGeometries(geos, false), material);
      me.castShadow = cast; me.receiveShadow = true; me.matrixAutoUpdate = false; cena.add(me);
      geos.forEach((g) => g.dispose());
    }
  }
  // ---------- zonas (câmera + nomes) ----------
  const zonas = {
    geral:     { nome: 'Visão Geral', alvo: [-2, 0, 0.5], dist: 50, orbita: true },
    gerencia:  { nome: 'Gerência',   alvo: [-14, 0.5, -7.2], dist: 17, x0: X0, x1: XG, z0: Z0, z1: CZ0 },
    salao:     { nome: 'Salão',      alvo: [2.5, 0.5, 7.2], dist: 27, x0: XR, x1: X1, z0: CZ1, z1: Z1 },
    lounge:    { nome: 'Lounge',     alvo: [-3.2, 0.3, -7.2], dist: 19, x0: XG, x1: XL, z0: Z0, z1: CZ0 },
    cozinha:   { nome: 'Cozinha',    alvo: [6.2, 0.3, -7.0], dist: 16, x0: XL, x1: XC, z0: Z0, z1: CZ0 },
    recepcao:  { nome: 'Recepção',   alvo: [-14.2, 0.5, 7.2], dist: 17, x0: X0, x1: XR, z0: CZ1, z1: Z1 },
  };
  for (const [k, z] of Object.entries(zonas)) SALAS[k] = { nome: z.nome, x0: z.x0, x1: z.x1, z0: z.z0, z1: z.z1 };
  SALAS.reuniao = { nome: 'Sala de reunião', x0: XC, x1: X1, z0: Z0, z1: CZ0 };

  // ---------- por quadro ----------
  function atualizar(camera, dt, t) {
    const k = Math.min(1, dt * 7), aerea = camera.position.y > 7;
    for (const p of paredes) {
      let alvo;
      if (p.interna) alvo = aerea ? 0.5 : 1; // vista de cima: divisórias baixas para ver dentro das salas
      else alvo = ((camera.position.x - p.cx) * p.normal.x + (camera.position.z - p.cz) * p.normal.y > 0.3) ? 0.16 : 1;
      p.escala += (alvo - p.escala) * k;
      p.g.scale.y = p.escala;
    }
    for (const f of animados) f(t);
  }

  return { cena, colisores, salas, pois, zonas, rota, atualizar, definirNoite, telaCerebro, limites, centro, grafo: { nos, viz } };
}
