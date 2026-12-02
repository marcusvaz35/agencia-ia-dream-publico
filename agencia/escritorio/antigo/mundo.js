// O prédio do escritório: terreno, pisos com textura, paredes que abaixam
// (cutaway), janelas, móveis detalhados por sala, área externa e luz dia/noite.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const SALAS = {
  gerencia:  { nome: 'Sala do Gerente',        x0: -20, z0: -14, x1: -8, z1: -5 },
  reuniao:   { nome: 'Sala de Reunião',        x0: -20, z0: -5,  x1: -8, z1: 4 },
  cozinha:   { nome: 'Cozinha',                x0: -20, z0: 4,   x1: -8, z1: 14 },
  trabalho:  { nome: 'Área de Trabalho',       x0: -8,  z0: -14, x1: 20, z1: 0 },
  lounge:    { nome: 'Lounge',                 x0: -8,  z0: 0,   x1: 8,  z1: 14 },
  comercial: { nome: 'Comercial e Financeiro', x0: 8,   z0: 0,   x1: 20, z1: 14 },
};

// ---------- utilidades ----------
let semente = 11;
const rnd = () => ((semente = (semente * 16807) % 2147483647) / 2147483647);
const cacheMat = new Map();
export function mat(cor, rug = 0.8, extra = {}) {
  const k = String(cor) + rug + JSON.stringify(extra, (_, v) => (v && v.isTexture ? v.uuid : v));
  if (!cacheMat.has(k)) cacheMat.set(k, new THREE.MeshStandardMaterial({ color: cor, roughness: rug, ...extra }));
  return cacheMat.get(k);
}
function texCanvas(tam, desenhar, rep = [1, 1]) {
  const c = document.createElement('canvas');
  c.width = c.height = tam;
  desenhar(c.getContext('2d'), tam);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(rep[0], rep[1]);
  t.anisotropy = 8;
  return t;
}
const tom = (base, var_) => '#' + new THREE.Color(base).offsetHSL(0, (rnd() - 0.5) * var_ * 0.3, (rnd() - 0.5) * var_).getHexString();

const desenhaMadeira = (base) => (g, n) => {
  const tabuas = 8, h = n / tabuas;
  for (let i = 0; i < tabuas; i++) {
    g.fillStyle = tom(base, 0.07);
    g.fillRect(0, i * h, n, h);
    for (let k = 0; k < 16; k++) {
      g.strokeStyle = `rgba(40,20,5,${0.03 + rnd() * 0.06})`;
      g.lineWidth = 0.6 + rnd() * 1.6;
      const y = i * h + rnd() * h;
      g.beginPath(); g.moveTo(0, y);
      g.bezierCurveTo(n * 0.3, y + (rnd() - 0.5) * 6, n * 0.65, y + (rnd() - 0.5) * 6, n, y + (rnd() - 0.5) * 4);
      g.stroke();
    }
    g.fillStyle = 'rgba(30,15,5,.45)';
    g.fillRect(0, i * h, n, 2);
    const corte = ((i % 2) * 0.5 + rnd() * 0.25) * n;
    g.fillRect(corte, i * h, 2, h);
  }
};
const desenhaPiso = (a, b) => (g, n) => {
  const q = n / 8;
  for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
    g.fillStyle = tom((i + j) % 2 ? a : b, 0.03);
    g.fillRect(i * q, j * q, q, q);
  }
  g.strokeStyle = 'rgba(120,110,100,.55)'; g.lineWidth = 3;
  for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * q, 0); g.lineTo(i * q, n); g.stroke(); g.beginPath(); g.moveTo(0, i * q); g.lineTo(n, i * q); g.stroke(); }
};
const desenhaConcreto = (base) => (g, n) => {
  g.fillStyle = base; g.fillRect(0, 0, n, n);
  for (let i = 0; i < 2500; i++) { g.fillStyle = `rgba(${rnd() > 0.5 ? '255,255,255' : '0,0,0'},${rnd() * 0.05})`; g.fillRect(rnd() * n, rnd() * n, 2 + rnd() * 3, 2 + rnd() * 3); }
};
const desenhaGrama = (g, n) => {
  g.fillStyle = '#5f9a3e'; g.fillRect(0, 0, n, n);
  for (let i = 0; i < 9000; i++) {
    g.strokeStyle = tom(rnd() > 0.5 ? '#6fae46' : '#4f8634', 0.12);
    g.lineWidth = 1;
    const x = rnd() * n, y = rnd() * n;
    g.beginPath(); g.moveTo(x, y); g.lineTo(x + (rnd() - 0.5) * 3, y - 3 - rnd() * 4); g.stroke();
  }
};
const desenhaTapete = (c1, c2, c3) => (g, n) => {
  g.fillStyle = c1; g.fillRect(0, 0, n, n);
  g.strokeStyle = c2; g.lineWidth = n * 0.04; g.strokeRect(n * 0.06, n * 0.06, n * 0.88, n * 0.88);
  g.strokeStyle = c3; g.lineWidth = n * 0.012; g.strokeRect(n * 0.13, n * 0.13, n * 0.74, n * 0.74);
  g.fillStyle = c2;
  for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) {
    const x = n * (0.22 + i * 0.14), y = n * (0.22 + j * 0.14);
    g.beginPath(); g.moveTo(x, y - 14); g.lineTo(x + 14, y); g.lineTo(x, y + 14); g.lineTo(x - 14, y); g.closePath(); g.fill();
  }
  for (let i = 0; i < 3000; i++) { g.fillStyle = `rgba(0,0,0,${rnd() * 0.05})`; g.fillRect(rnd() * n, rnd() * n, 2, 2); }
};
const desenhaArte = (paleta) => (g, n) => {
  g.fillStyle = paleta[0]; g.fillRect(0, 0, n, n);
  for (let i = 0; i < 7; i++) {
    g.fillStyle = paleta[1 + (i % (paleta.length - 1))];
    g.globalAlpha = 0.85;
    if (rnd() > 0.5) { g.beginPath(); g.arc(rnd() * n, rnd() * n, n * (0.08 + rnd() * 0.22), 0, Math.PI * 2); g.fill(); }
    else g.fillRect(rnd() * n * 0.7, rnd() * n * 0.7, n * (0.1 + rnd() * 0.35), n * (0.1 + rnd() * 0.35));
  }
  g.globalAlpha = 1;
};
const desenhaTela = (cor) => (g, n) => {
  g.fillStyle = '#0f172a'; g.fillRect(0, 0, n, n);
  g.fillStyle = cor; g.fillRect(0, 0, n, n * 0.08);
  for (let i = 0; i < 14; i++) {
    g.fillStyle = ['#60a5fa', '#a78bfa', '#34d399', '#fbbf24', '#e2e8f0'][Math.floor(rnd() * 5)];
    g.globalAlpha = 0.85;
    g.fillRect(n * (0.06 + rnd() * 0.1), n * (0.14 + i * 0.058), n * (0.15 + rnd() * 0.6), n * 0.022);
  }
  g.globalAlpha = 1;
};
const desenhaCeu = (topo, meio, horizonte) => (g, n) => {
  const gr = g.createLinearGradient(0, 0, 0, n);
  gr.addColorStop(0, topo); gr.addColorStop(0.6, meio); gr.addColorStop(1, horizonte);
  g.fillStyle = gr; g.fillRect(0, 0, n, n);
};

// ---------- construção ----------
export function criarMundo() {
  const cena = new THREE.Scene();
  const ceuDia = texCanvas(256, desenhaCeu('#5d9ce0', '#a9cdf0', '#f7dcb4'));
  const ceuNoite = texCanvas(256, desenhaCeu('#070b18', '#121a33', '#2b2f4d'));
  cena.background = ceuDia;
  cena.fog = new THREE.Fog(0xcfe0f0, 70, 170);

  const add = (o, pai = cena) => { o.traverse?.((x) => { if (x.isMesh) { x.castShadow = true; x.receiveShadow = true; } }); pai.add(o); return o; };
  const caixa = (w, h, d, material, x, y, z, pai = cena, r = 0) => {
    const geo = r > 0 ? new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2, h / 2, d / 2)) : new THREE.BoxGeometry(w, h, d);
    const mm = new THREE.Mesh(geo, typeof material === 'string' || typeof material === 'number' ? mat(material) : material);
    mm.position.set(x, y + h / 2, z);
    return add(mm, pai);
  };
  const cil = (rt, rb, h, material, x, y, z, pai = cena, seg = 20) => {
    const mm = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), typeof material === 'object' ? material : mat(material));
    mm.position.set(x, y + h / 2, z);
    return add(mm, pai);
  };
  const esfera = (r, material, x, y, z, pai = cena) => {
    const mm = new THREE.Mesh(new THREE.SphereGeometry(r, 18, 14), typeof material === 'object' ? material : mat(material));
    mm.position.set(x, y, z);
    return add(mm, pai);
  };
  const grupo = (x, z, rot = 0, y = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rot; cena.add(g); return g; };
  const plano = (w, d, material, x, y, z) => {
    const p = new THREE.Mesh(new THREE.PlaneGeometry(w, d), material);
    p.rotation.x = -Math.PI / 2; p.position.set(x, y, z); p.receiveShadow = true;
    cena.add(p); return p;
  };

  // ---- luzes ----
  const hemi = new THREE.HemisphereLight(0xcfe4ff, 0x8a7356, 1.1);
  cena.add(hemi);
  const sol = new THREE.DirectionalLight(0xfff0d8, 2.6);
  sol.position.set(-22, 38, 26);
  sol.castShadow = true;
  sol.shadow.mapSize.set(4096, 4096);
  Object.assign(sol.shadow.camera, { left: -38, right: 38, top: 38, bottom: -38, near: 1, far: 120 });
  sol.shadow.bias = -0.0004;
  sol.shadow.normalBias = 0.02;
  cena.add(sol);
  const luzesInternas = [];

  // ---- terreno ----
  plano(320, 320, mat('#ffffff', 0.95, { map: texCanvas(512, desenhaGrama, [60, 60]) }), 0, -0.02, 0);
  caixa(41, 0.3, 29, '#d8cdbd', 0, -0.3, 0); // fundação
  const calcada = mat('#ffffff', 0.9, { map: texCanvas(256, desenhaConcreto('#c9c4bb'), [1, 5]) });
  caixa(4, 0.04, 26, calcada, 0, -0.02, 27);
  // pátio com piscina (lado de fora, sudeste)
  const deck = mat('#ffffff', 0.75, { map: texCanvas(512, desenhaMadeira('#b07a4a'), [4, 3]) });
  caixa(15, 0.14, 11, deck, 13, -0.12, 19.6);
  caixa(8.4, 0.16, 4.4, '#efe9df', 13.5, -0.12, 19.4, cena, 0.05);
  const agua = new THREE.Mesh(new THREE.PlaneGeometry(7.6, 3.6), new THREE.MeshStandardMaterial({ color: 0x3fb4e8, roughness: 0.08, metalness: 0.1, emissive: 0x0b6fa4, emissiveIntensity: 0.35, transparent: true, opacity: 0.9 }));
  agua.rotation.x = -Math.PI / 2; agua.position.set(13.5, 0.045, 19.4); cena.add(agua);
  for (const x of [9, 11.2, 15.8, 18]) { // espreguiçadeiras
    const g = grupo(x, 23.2, Math.PI);
    caixa(0.75, 0.25, 1.9, '#f5f5f4', 0, 0.02, 0, g, 0.06);
    caixa(0.7, 0.1, 1.2, '#38bdf8', 0, 0.27, 0.3, g, 0.04);
    const encosto = caixa(0.7, 0.75, 0.12, '#f5f5f4', 0, 0.2, -0.75, g, 0.05);
    encosto.rotation.x = -0.6;
  }
  { const g = grupo(10.1, 22.4); cil(0.04, 0.04, 2.3, '#e5e7eb', 0, 0, 0, g); const guarda = new THREE.Mesh(new THREE.ConeGeometry(1.4, 0.55, 12), mat('#f97316', 0.8)); guarda.position.y = 2.35; add(guarda, g); }
  { const g = grupo(7.6, 16.4, Math.PI / 2); caixa(1.2, 0.85, 0.6, '#374151', 0, 0, 0, g, 0.04); caixa(1.2, 0.12, 0.6, '#1f2937', 0, 0.85, 0, g, 0.04); caixa(1.3, 0.04, 0.65, '#9ca3af', 0, 0.97, 0, g); }

  // árvores, cercas vivas e flores
  const folhas = ['#4f8a34', '#5e9b3c', '#3f7a2c', '#6aa646'];
  function arvore(x, z, s) {
    const g = grupo(x, z);
    cil(0.16 * s, 0.24 * s, 2.2 * s, '#6b4a2f', 0, 0, 0, g, 10);
    for (let i = 0; i < 6; i++) {
      const b = new THREE.Mesh(new THREE.IcosahedronGeometry((0.9 + rnd() * 0.6) * s, 1), mat(folhas[i % 4], 0.9, { flatShading: true }));
      b.position.set((rnd() - 0.5) * 1.6 * s, (2.4 + rnd() * 1.4) * s, (rnd() - 0.5) * 1.6 * s);
      add(b, g);
    }
  }
  for (let i = 0; i < 70; i++) {
    const a = rnd() * Math.PI * 2, r = 28 + rnd() * 45;
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    if (Math.abs(x) < 5 && z > 12) continue;
    if (x > 4 && x < 23 && z > 12 && z < 27) continue;
    arvore(x, z, 0.8 + rnd() * 0.6);
  }
  for (const [x0, x1] of [[-20, -3], [3, 5.5]]) {
    caixa(x1 - x0, 0.8, 0.8, mat('#4a7f33', 0.95), (x0 + x1) / 2, 0, 15, cena, 0.3);
  }
  for (let i = 0; i < 60; i++) {
    const x = -19.5 + rnd() * 16, cores = ['#f472b6', '#facc15', '#f87171', '#ffffff', '#a78bfa'];
    esfera(0.09, mat(cores[i % 5], 0.7), x, 0.85 + rnd() * 0.08, 14.8 + (rnd() - 0.5) * 0.6);
  }
  for (const z of [17, 22, 27, 32]) for (const x of [-2.7, 2.7]) { // postes
    cil(0.05, 0.07, 3, '#1f2937', x, 0, z, cena, 8);
    const l = new THREE.Mesh(new THREE.SphereGeometry(0.2, 14, 10), mat('#fff7d6', 0.3, { emissive: 0xffe2a0, emissiveIntensity: 0.3 }));
    l.position.set(x, 3.05, z); add(l); luzesInternas.push({ mesh: l });
  }

  // ---- pisos ----
  const pisos = {
    gerencia: mat('#ffffff', 0.6, { map: texCanvas(512, desenhaMadeira('#6e4127'), [3, 2.3]) }),
    reuniao: mat('#ffffff', 0.6, { map: texCanvas(512, desenhaMadeira('#b48455'), [3, 2.3]) }),
    cozinha: mat('#ffffff', 0.35, { map: texCanvas(512, desenhaPiso('#f1ece4', '#d9d2c6'), [3, 2.5]) }),
    trabalho: mat('#ffffff', 0.65, { map: texCanvas(512, desenhaMadeira('#a8794b'), [7, 3.5]) }),
    lounge: mat('#ffffff', 0.6, { map: texCanvas(512, desenhaMadeira('#93603a'), [4, 3.5]) }),
    comercial: mat('#ffffff', 0.5, { map: texCanvas(512, desenhaConcreto('#b9b4ac'), [3, 3.5]) }),
  };
  for (const [id, s] of Object.entries(SALAS)) {
    plano(s.x1 - s.x0, s.z1 - s.z0, pisos[id], (s.x0 + s.x1) / 2, 0.01, (s.z0 + s.z1) / 2);
    const luz = new THREE.PointLight(0xffd9a8, 6, 16, 1.6);
    luz.position.set((s.x0 + s.x1) / 2, 2.6, (s.z0 + s.z1) / 2);
    cena.add(luz);
    luzesInternas.push({ luz });
  }

  // ---- paredes (abaixam quando estão entre a câmera e as salas) ----
  const ALT = 2.8, ESP = 0.22;
  const paredes = [], colisores = [];
  const matInt = mat('#efe6d8', 0.9), matExt = mat('#e4d3bd', 0.9), matRodape = mat('#fbf7f0', 0.6), matTopo = mat('#5b4636', 0.8);
  function parede(x0, z0, x1, z1, normal = null) {
    const horiz = z0 === z1;
    const comp = Math.abs(horiz ? x1 - x0 : z1 - z0) + ESP;
    const w = horiz ? comp : ESP, d = horiz ? ESP : comp;
    const pos = new THREE.Vector3((x0 + x1) / 2, 0, (z0 + z1) / 2);
    const geo = new THREE.BoxGeometry(w, ALT, d); geo.translate(0, ALT / 2, 0);
    const corpo = new THREE.Mesh(geo, normal ? matExt : matInt);
    const topo = new THREE.Mesh(new THREE.BoxGeometry(w + 0.01, 0.04, d + 0.01), matTopo);
    const rod = new THREE.Mesh(new THREE.BoxGeometry(w + (horiz ? 0 : 0.04), 0.13, d + (horiz ? 0.04 : 0)), matRodape);
    corpo.position.copy(pos); topo.position.copy(pos); rod.position.copy(pos).setY(0.065);
    for (const o of [corpo, topo, rod]) add(o);
    const p = { corpo, topo, normal, decor: [], paineis: [], escala: 1, horiz, fixo: horiz ? z0 : x0, a: Math.min(horiz ? x0 : z0, horiz ? x1 : z1), b: Math.max(horiz ? x0 : z0, horiz ? x1 : z1) };
    paredes.push(p);
    colisores.push({ x0: Math.min(x0, x1) - ESP / 2, x1: Math.max(x0, x1) + ESP / 2, z0: Math.min(z0, z1) - ESP / 2, z1: Math.max(z0, z1) + ESP / 2 });
    return p;
  }
  const pX = (z, trechos, n) => trechos.map(([a, b]) => parede(a, z, b, z, n));
  const pZ = (x, trechos, n) => trechos.map(([a, b]) => parede(x, a, x, b, n));
  const oeste = pZ(-20, [[-14, 14]], new THREE.Vector2(-1, 0))[0];
  const leste = pZ(20, [[-14, 14]], new THREE.Vector2(1, 0))[0];
  const norte = pX(-14, [[-20, 20]], new THREE.Vector2(0, -1))[0];
  pX(14, [[-20, -2], [2, 20]], new THREE.Vector2(0, 1));
  pZ(-8, [[-14, -10.6], [-8.4, -0.9], [0.9, 7.9], [10.1, 14]]);
  pX(-5, [[-20, -15.2], [-12.8, -8]]);
  pX(4, [[-20, -15.2], [-12.8, -8]]);
  pX(0, [[-8, -2], [2, 9], [11, 20]]);
  pZ(8, [[0, 5], [7.2, 14]]);

  // pintura / papel de parede de cada sala (no lado da parede que dá para a sala)
  const desenhaPapel = (c1, c2, listra) => (g, n) => {
    g.fillStyle = c1; g.fillRect(0, 0, n, n);
    if (listra) { g.fillStyle = c2; for (let x = 0; x < n; x += n / 8) g.fillRect(x, 0, n / 16, n); }
    for (let i = 0; i < 1500; i++) { g.fillStyle = `rgba(0,0,0,${rnd() * 0.03})`; g.fillRect(rnd() * n, rnd() * n, 2, 2); }
  };
  const PINTURA = {
    gerencia: desenhaPapel('#355964', '#3d6470', true),
    reuniao: desenhaPapel('#a9b89c', '#a9b89c', false),
    cozinha: desenhaPapel('#b6dccf', '#a8d3c4', true),
    trabalho: desenhaPapel('#ecdcc6', '#ecdcc6', false),
    lounge: desenhaPapel('#c96a4f', '#c96a4f', false),
    comercial: desenhaPapel('#b9abd8', '#c4b8de', true),
  };
  const texturasPintura = Object.fromEntries(Object.entries(PINTURA).map(([k, d]) => [k, texCanvas(256, d)]));
  function painel(p, a, b, sala, sinal) {
    const len = b - a;
    const geo = new THREE.PlaneGeometry(len, ALT - 0.01); geo.translate(0, (ALT - 0.01) / 2, 0);
    const tx = texturasPintura[sala].clone(); tx.repeat.set(len / 1.6, 1.6); tx.needsUpdate = true;
    const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tx, roughness: 0.92 }));
    m.receiveShadow = true;
    if (p.horiz) { m.position.set((a + b) / 2, 0, p.fixo + sinal * (ESP / 2 + 0.004)); m.rotation.y = sinal > 0 ? 0 : Math.PI; }
    else { m.position.set(p.fixo + sinal * (ESP / 2 + 0.004), 0, (a + b) / 2); m.rotation.y = sinal > 0 ? Math.PI / 2 : -Math.PI / 2; }
    cena.add(m);
    p.paineis.push(m);
  }
  for (const [id, s] of Object.entries(SALAS)) {
    for (const p of paredes) {
      const [lim0, lim1, ini, fim] = p.horiz ? [s.z0, s.z1, s.x0, s.x1] : [s.x0, s.x1, s.z0, s.z1];
      const a = Math.max(p.a, ini), b = Math.min(p.b, fim);
      if (b - a < 0.05) continue;
      if (p.fixo === lim0) painel(p, a, b, id, 1);
      else if (p.fixo === lim1) painel(p, a, b, id, -1);
    }
  }

  // janelas e quadros: só aparecem quando a parede está inteira
  const CORTINAS = ['#c9a24a', '#8a9a5b', '#d8cbb6', '#b5654a', '#6b7fa8'];
  const METAL_CORTINA = mat('#8b6b3d', 0.4, { metalness: 0.5 });
  const vidro = new THREE.MeshStandardMaterial({ color: 0xcfe8ff, roughness: 0.05, metalness: 0.2, emissive: 0x9ecbff, emissiveIntensity: 0.35 });
  const moldura = mat('#fbf7f0', 0.5);
  function janela(p, x, z, rot, w = 2.2) {
    const g = grupo(x, z, rot);
    for (const lado of [-1, 1]) {
      const f = new THREE.Group(); f.position.z = lado * (ESP / 2 + 0.005); if (lado < 0) f.rotation.y = Math.PI; g.add(f);
      caixa(w + 0.16, 0.08, 0.06, moldura, 0, 0.9, 0, f);
      caixa(w + 0.16, 0.08, 0.06, moldura, 0, 2.3, 0, f);
      for (const xx of [-w / 2 - 0.04, 0, w / 2 + 0.04]) caixa(0.06, 1.42, 0.05, moldura, xx, 0.92, 0, f);
      caixa(w, 0.04, 0.04, moldura, 0, 1.62, 0, f);
      const v = new THREE.Mesh(new THREE.PlaneGeometry(w, 1.36), vidro); v.position.set(0, 1.62, 0.01); f.add(v);
      caixa(w + 0.3, 0.05, 0.16, moldura, 0, 0.86, 0.06, f);
      if (lado > 0) { // cortinas do lado de dentro
        cil(0.015, 0.015, w + 1.0, METAL_CORTINA, 0, 0, 0.12, f, 8).rotation.z = Math.PI / 2;
        f.children[f.children.length - 1].position.set(0, 2.5, 0.12);
        const tecido = mat(CORTINAS[Math.floor(rnd() * CORTINAS.length)], 0.95);
        for (const lx of [-1, 1]) for (let i = 0; i < 4; i++) {
          const dobra = new THREE.Mesh(new THREE.CapsuleGeometry(0.05, 1.85, 4, 8), tecido);
          dobra.position.set(lx * (w / 2 + 0.12 + i * 0.075), 1.5, 0.12 + (i % 2) * 0.025);
          dobra.scale.set(1, 1, 0.55);
          add(dobra, f);
        }
      }
    }
    p.decor.push(g);
  }
  function quadro(p, x, z, rot, w, h, paleta, y = 1.65) {
    const g = grupo(x, z, rot);
    caixa(w + 0.1, h + 0.1, 0.05, '#2b2118', 0, y - (h + 0.1) / 2, 0.135, g);
    const t = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat('#ffffff', 0.85, { map: texCanvas(256, desenhaArte(paleta)) }));
    t.position.set(0, y, 0.165); g.add(t);
    p.decor.push(g);
  }
  for (const x of [-16.6, -3, 3, 9, 15]) janela(norte, x, -14, 0); // em -11 fica a TV do cérebro
  for (const z of [-10, 0, 9]) janela(oeste, -20, z, Math.PI / 2);
  for (const z of [-10, -4, 4, 10]) janela(leste, 20, z, -Math.PI / 2);
  quadro(norte, 13.2, -14, 0, 1.2, 0.9, ['#e0f2fe', '#0ea5e9', '#f43f5e', '#facc15', '#1f2937'], 1.7);
  quadro(oeste, -20, 6.5, Math.PI / 2, 1.3, 1.0, ['#fef3c7', '#16a34a', '#f97316', '#0f766e']);

  // ---- móveis ----
  const MADEIRA = mat('#ffffff', 0.55, { map: texCanvas(256, desenhaMadeira('#8a5a33'), [1, 1]) });
  const MADEIRA_CLARA = mat('#ffffff', 0.55, { map: texCanvas(256, desenhaMadeira('#c4986a'), [1, 1]) });
  const PRETO = mat('#22252b', 0.45), METAL = mat('#c7ccd3', 0.3, { metalness: 0.7 });

  function planta(x, z, s = 1, tipo = 0) {
    const g = grupo(x, z);
    cil(0.2 * s, 0.15 * s, 0.38 * s, mat(['#e7e2d8', '#3f3f46', '#b45309'][tipo % 3], 0.6), 0, 0, 0, g, 20);
    cil(0.19 * s, 0.19 * s, 0.02, '#4a3020', 0, 0.37 * s, 0, g);
    for (let i = 0; i < 9; i++) {
      const f = new THREE.Mesh(new THREE.SphereGeometry(0.16 * s, 10, 8), mat(folhas[i % 4], 0.8));
      const a = (i / 9) * Math.PI * 2;
      f.scale.set(0.45, 1.6, 0.18);
      f.position.set(Math.cos(a) * 0.14 * s, (0.62 + rnd() * 0.35) * s, Math.sin(a) * 0.14 * s);
      f.rotation.set(Math.sin(a) * 0.7, -a, Math.cos(a) * 0.7);
      add(f, g);
    }
  }
  function cadeiraEscritorio(x, z, rot = 0, cor = '#2f3542') {
    const g = grupo(x, z, rot);
    for (let i = 0; i < 5; i++) {
      const a = (i / 5) * Math.PI * 2;
      const perna = caixa(0.32, 0.04, 0.05, PRETO, Math.cos(a) * 0.16, 0.06, Math.sin(a) * 0.16, g);
      perna.rotation.y = -a;
      esfera(0.035, PRETO, Math.cos(a) * 0.3, 0.035, Math.sin(a) * 0.3, g);
    }
    cil(0.03, 0.03, 0.32, METAL, 0, 0.08, 0, g);
    caixa(0.52, 0.08, 0.5, mat(cor, 0.85), 0, 0.4, 0, g, 0.04);
    const enc = caixa(0.48, 0.58, 0.07, mat(cor, 0.85), 0, 0.5, -0.27, g, 0.05);
    enc.rotation.x = -0.12;
    for (const l of [-1, 1]) { caixa(0.04, 0.2, 0.04, PRETO, l * 0.26, 0.42, -0.02, g); caixa(0.06, 0.03, 0.3, PRETO, l * 0.26, 0.62, 0, g, 0.01); }
    return g;
  }
  const corTela = ['#3b82f6', '#8b5cf6', '#10b981', '#f59e0b', '#ec4899'];
  function mesa(x, z, comCadeira = true, cor = corTela[Math.floor(rnd() * 5)]) {
    const g = grupo(x, z);
    caixa(1.7, 0.06, 0.82, MADEIRA, 0, 0.72, 0, g, 0.02);
    caixa(0.45, 0.68, 0.76, mat('#e7e2d8', 0.6), 0.6, 0.04, 0, g, 0.02); // gaveteiro
    for (const y of [0.18, 0.4, 0.6]) caixa(0.04, 0.02, 0.02, METAL, 0.6, y, -0.39, g);
    caixa(0.05, 0.72, 0.7, PRETO, -0.8, 0, 0, g);
    caixa(0.4, 0.4, 0.04, mat('#e7e2d8', 0.6), -0.55, 0.3, 0.36, g); // painel
    // monitor
    caixa(0.24, 0.02, 0.16, PRETO, 0, 0.78, 0.18, g, 0.01);
    cil(0.02, 0.02, 0.2, PRETO, 0, 0.78, 0.2, g, 10);
    caixa(0.72, 0.44, 0.035, PRETO, 0, 0.92, 0.2, g, 0.015);
    const txTela = texCanvas(256, desenhaTela(cor));
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.68, 0.39), mat('#ffffff', 0.4, { map: txTela, emissive: 0xffffff, emissiveMap: txTela, emissiveIntensity: 0.6 }));
    tela.position.set(0, 1.14, 0.18); tela.rotation.y = Math.PI; g.add(tela);
    caixa(0.46, 0.025, 0.15, mat('#e5e7eb', 0.5), -0.05, 0.78, -0.17, g, 0.01); // teclado
    caixa(0.06, 0.025, 0.1, mat('#e5e7eb', 0.5), 0.32, 0.78, -0.17, g, 0.012); // mouse
    if (rnd() > 0.35) { cil(0.04, 0.035, 0.1, mat(['#ffffff', '#f87171', '#60a5fa', '#fde68a'][Math.floor(rnd() * 4)], 0.4), -0.6, 0.78, 0.1, g, 14); }
    if (rnd() > 0.5) { planta(x + 0.62, z + 0.22, 0.35); }
    else { for (let i = 0; i < 3; i++) caixa(0.22, 0.04, 0.3, mat(tom('#c2410c', 0.3), 0.7), 0.58, 0.78 + i * 0.04, 0.15, g); }
    if (comCadeira) cadeiraEscritorio(x, z - 0.8);
    return g;
  }
  function sofa(x, z, rot, cor, larg = 2.3) {
    const g = grupo(x, z, rot), c = mat(cor, 0.95);
    caixa(larg, 0.3, 0.92, c, 0, 0.08, 0, g, 0.08);
    const n = larg > 2 ? 3 : 2, w = (larg - 0.4) / n;
    for (let i = 0; i < n; i++) {
      caixa(w - 0.03, 0.14, 0.7, c, -larg / 2 + 0.2 + w / 2 + i * w, 0.38, 0.08, g, 0.06);
      const enc = caixa(w - 0.04, 0.5, 0.2, c, -larg / 2 + 0.2 + w / 2 + i * w, 0.42, -0.32, g, 0.08);
      enc.rotation.x = -0.12;
    }
    for (const l of [-1, 1]) caixa(0.2, 0.62, 0.92, c, l * (larg / 2 - 0.1), 0.08, 0, g, 0.08);
    for (const lx of [-1, 1]) for (const lz of [-1, 1]) cil(0.03, 0.025, 0.08, PRETO, lx * (larg / 2 - 0.12), 0, lz * 0.36, g, 8);
    caixa(0.36, 0.34, 0.12, mat(tom('#fde68a', 0.2), 0.9), -larg / 2 + 0.45, 0.48, -0.15, g, 0.05).rotation.z = 0.2;
    return g;
  }
  function poltrona(x, z, rot, cor) { return sofa(x, z, rot, cor, 1.05); }
  function tapete(x, z, w, d, cores) { plano(w, d, mat('#ffffff', 0.95, { map: texCanvas(512, desenhaTapete(...cores)) }), x, 0.02, z); }
  function estante(x, z, rot, w = 2.0) {
    const g = grupo(x, z, rot);
    caixa(w, 2.1, 0.38, MADEIRA, 0, 0, 0, g);
    for (let p = 0; p < 4; p++) {
      caixa(w - 0.08, 0.03, 0.34, MADEIRA_CLARA, 0, 0.12 + p * 0.5, 0.02, g);
      let xx = -w / 2 + 0.1;
      while (xx < w / 2 - 0.15) {
        const lw = 0.04 + rnd() * 0.05, lh = 0.26 + rnd() * 0.16;
        if (rnd() > 0.85) { cil(0.06, 0.05, 0.22, mat(tom('#94a3b8', 0.3), 0.3), xx + 0.05, 0.15 + p * 0.5, 0.05, g, 12); xx += 0.18; continue; }
        caixa(lw, lh, 0.26, mat(tom(['#b91c1c', '#1d4ed8', '#15803d', '#ca8a04', '#7c3aed', '#f5f5f4'][Math.floor(rnd() * 6)], 0.15), 0.7), xx, 0.15 + p * 0.5, 0.04, g);
        xx += lw + 0.006;
      }
    }
  }
  function luminaria(x, z, h = 1.6) {
    const g = grupo(x, z);
    cil(0.18, 0.2, 0.04, PRETO, 0, 0, 0, g);
    cil(0.015, 0.015, h, METAL, 0, 0.04, 0, g, 8);
    const cupula = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.26, 0.32, 24, 1, true), mat('#fff4dc', 0.9, { emissive: 0xffd9a0, emissiveIntensity: 0.25, side: THREE.DoubleSide }));
    cupula.position.y = h + 0.04; add(cupula, g);
    luzesInternas.push({ mesh: cupula });
  }
  function tvParede(x, z, rot, w, p) {
    const g = grupo(x, z, rot);
    caixa(w, w * 0.56, 0.06, PRETO, 0, 1.1, 0.14, g, 0.02);
    const txTv = texCanvas(256, desenhaArte(['#0c4a6e', '#38bdf8', '#f472b6', '#fde047']));
    const t = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.08, w * 0.56 - 0.08), mat('#ffffff', 0.3, { map: txTv, emissive: 0xffffff, emissiveMap: txTv, emissiveIntensity: 0.5 }));
    t.position.set(0, 1.1 + w * 0.28, 0.175); g.add(t);
    if (p) p.decor.push(g);
    return g;
  }

  // TV de 100" (2,21 m x 1,25 m) na parede da Sala do Gerente: mostra o Segundo Cérebro ao vivo (cerebro-tv.js)
  const telaCerebro = (() => {
    const canvas = document.createElement('canvas'); canvas.width = 1280; canvas.height = 720;
    const textura = new THREE.CanvasTexture(canvas); textura.colorSpace = THREE.SRGBColorSpace; textura.anisotropy = 8;
    const W = 2.21, H = 1.245, y = 1.72;
    const g = grupo(-12.0, -14, 0);
    caixa(W + 0.08, H + 0.08, 0.07, PRETO, 0, y - (H + 0.08) / 2, 0.15, g, 0.02);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: textura, toneMapped: false }));
    tela.position.set(0, y, 0.19); g.add(tela);
    const led = new THREE.Mesh(new THREE.PlaneGeometry(0.05, 0.012), new THREE.MeshBasicMaterial({ color: 0x22c55e }));
    led.position.set(W / 2 - 0.06, y - H / 2 - 0.022, 0.19); g.add(led);
    caixa(1.6, 0.06, 0.32, PRETO, 0, 0.32, 0.3, g, 0.02); // rack embaixo
    caixa(1.6, 0.04, 0.32, MADEIRA, 0, 0.62, 0.3, g, 0.02);
    for (const xx of [-0.75, 0.75]) caixa(0.05, 0.3, 0.3, PRETO, xx, 0.32, 0.3, g);
    norte.decor.push(g);
    return { canvas, textura };
  })();

  // Sala do gerente
  tapete(-14, -9.6, 5.2, 3.6, ['#7f1d1d', '#f4e3c1', '#1e293b']);
  estante(-19.65, -10.5, Math.PI / 2, 2.6);
  planta(-9, -13.2, 1.3, 1);
  planta(-19.2, -5.8, 1.1, 2);
  poltrona(-16.2, -6.3, Math.PI, '#4b5563');
  poltrona(-12.4, -6.3, Math.PI, '#4b5563');
  caixa(0.9, 0.42, 0.6, MADEIRA, -14.3, 0, -6.4, cena, 0.03);
  luminaria(-9.6, -6, 1.5);
  { const g = grupo(-13.3, -8.9); cil(0.05, 0.07, 0.04, '#b8860b', 0, 0.78, 0, g); cil(0.02, 0.02, 0.1, '#d4a017', 0, 0.82, 0, g); const tac = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.03, 0.12, 14), mat('#d4a017', 0.25, { metalness: 0.8 })); tac.position.y = 0.98; add(tac, g); }

  // Sala de reunião
  caixa(5.4, 0.07, 1.7, MADEIRA, -14, 0.72, -0.5, cena, 0.04);
  caixa(0.5, 0.72, 0.5, PRETO, -16, 0, -0.5); caixa(0.5, 0.72, 0.5, PRETO, -12, 0, -0.5);
  for (let i = 0; i < 4; i++) { cadeiraEscritorio(-16.1 + i * 1.4, -1.75, 0, '#64748b'); cadeiraEscritorio(-16.1 + i * 1.4, 0.75, Math.PI, '#64748b'); }
  cadeiraEscritorio(-17.3, -0.5, Math.PI / 2, '#64748b');
  tvParede(-20, -0.5, Math.PI / 2, 2.6, oeste);
  planta(-9, -4.2, 1, 0);
  planta(-19.2, 3.2, 1, 2);
  { const g = grupo(-10.2, -4.7); caixa(2, 1.1, 0.04, '#f8fafc', 0, 0.9, 0, g, 0.01); caixa(2.08, 0.04, 0.12, METAL, 0, 0.88, 0.04, g); }

  // Cozinha
  const armario = mat('#f4efe6', 0.55), bancada = mat('#3f3f46', 0.25);
  for (let i = 0; i < 7; i++) {
    const x = -19.3 + i * 0.9;
    caixa(0.86, 0.86, 0.62, armario, x, 0.04, 13.5, cena, 0.02);
    caixa(0.12, 0.02, 0.02, METAL, x, 0.72, 13.17);
    caixa(0.86, 0.7, 0.36, armario, x, 1.6, 13.68, cena, 0.02);
  }
  caixa(6.4, 0.05, 0.68, bancada, -16.6, 0.9, 13.48);
  { const g = grupo(-15.2, 13.48); for (const [a, b] of [[-0.2, -0.12], [0.2, -0.12], [-0.2, 0.12], [0.2, 0.12]]) cil(0.08, 0.08, 0.012, PRETO, a, 0.95, b, g, 16); }
  caixa(0.6, 0.12, 0.5, mat('#9ca3af', 0.3, { metalness: 0.6 }), -17.8, 0.95, 13.45, cena, 0.02); // pia
  caixa(0.3, 0.38, 0.3, PRETO, -19.2, 0.95, 13.4, cena, 0.03); // cafeteira
  caixa(0.95, 2.0, 0.75, mat('#c0c4ca', 0.25, { metalness: 0.6 }), -10.3, 0.04, 13.3, cena, 0.04); // geladeira
  caixa(0.03, 0.6, 0.04, PRETO, -10.65, 1.2, 12.9); caixa(0.03, 0.4, 0.04, PRETO, -10.65, 0.5, 12.9);
  caixa(2.8, 0.88, 1.1, mat('#5b7a8c', 0.6), -14.5, 0.04, 8.8, cena, 0.03); // ilha
  caixa(3.0, 0.06, 1.25, mat('#f5f5f4', 0.2), -14.5, 0.92, 8.8, cena, 0.02);
  for (const x of [-15.5, -14.5, -13.5]) { cil(0.2, 0.2, 0.06, mat('#b45309', 0.7), x, 0.72, 7.85); cil(0.025, 0.025, 0.72, PRETO, x, 0, 7.85, cena, 8); }
  { cil(0.2, 0.14, 0.1, mat('#e7e2d8', 0.5), -14.4, 0.98, 8.9); for (let i = 0; i < 5; i++) esfera(0.06, mat(['#ef4444', '#f59e0b', '#84cc16'][i % 3], 0.5), -14.4 + (rnd() - 0.5) * 0.18, 1.1, 8.9 + (rnd() - 0.5) * 0.18); }
  { const g = grupo(-17.5, 6.5); cil(0.55, 0.55, 0.05, MADEIRA_CLARA, 0, 0.72, 0, g, 28); cil(0.06, 0.25, 0.72, PRETO, 0, 0, 0, g); }
  for (const [x, z, r] of [[-17.5, 5.6, 0], [-17.5, 7.4, Math.PI], [-18.4, 6.5, Math.PI / 2]]) cadeiraEscritorio(x, z, r, '#b45309');
  planta(-9, 4.8, 1, 0);

  // Área de trabalho
  tvParede(6, -14, 0, 3.0, norte);
  planta(-7.2, -13.2, 1.2, 1); planta(19.2, -13.2, 1.2, 0); planta(19.2, -0.8, 1, 2); planta(-7.2, -0.8, 1, 0);
  { const g = grupo(18.8, -7.8, -Math.PI / 2); caixa(1.6, 0.9, 0.5, armario, 0, 0, 0, g, 0.02); caixa(0.4, 0.5, 0.35, mat('#e5e7eb', 0.5), -0.4, 0.9, 0, g, 0.03); } // impressora
  { const g = grupo(-6.9, -7.8, Math.PI / 2); cil(0.18, 0.18, 1.1, mat('#e0f2fe', 0.2, { transparent: true, opacity: 0.8 }), 0, 0.5, 0, g); caixa(0.4, 0.5, 0.4, '#f8fafc', 0, 0, 0, g, 0.03); }

  // Lounge
  tapete(0, 10.6, 6.4, 4.2, ['#e9d8b4', '#9a3412', '#1e3a5f']);
  sofa(0, 12.9, Math.PI, '#5b7a8c', 2.8);
  poltrona(-2.9, 10.4, Math.PI / 2, '#d4a373');
  poltrona(2.9, 10.4, -Math.PI / 2, '#d4a373');
  caixa(1.5, 0.38, 0.8, MADEIRA, 0, 0, 10.4, cena, 0.04);
  for (let i = 0; i < 3; i++) caixa(0.32, 0.02, 0.42, mat(tom('#ef4444', 0.4), 0.6), -0.3 + i * 0.12, 0.38 + i * 0.02, 10.4 + i * 0.03);
  luminaria(-3.4, 12.8); luminaria(3.4, 12.8);
  { const g = grupo(3.8, 4.8); // sinuca
    caixa(2.5, 0.12, 1.4, MADEIRA, 0, 0.7, 0, g, 0.03);
    caixa(2.24, 0.03, 1.14, mat('#1f7a3a', 0.9), 0, 0.81, 0, g);
    for (const lx of [-1, 1]) for (const lz of [-1, 1]) { caixa(0.14, 0.7, 0.14, MADEIRA, lx * 1.05, 0, lz * 0.55, g, 0.02); cil(0.05, 0.05, 0.02, PRETO, lx * 1.1, 0.83, lz * 0.6, g, 10); }
    const cores = ['#facc15', '#2563eb', '#dc2626', '#7c3aed', '#f97316', '#16a34a', '#7f1d1d', '#111111', '#ffffff'];
    cores.forEach((c, i) => esfera(0.035, mat(c, 0.2), -0.3 + (i % 3) * 0.07 + Math.floor(i / 3) * 0.035, 0.87, (Math.floor(i / 3) - 1) * 0.07, g));
  }
  { const g = grupo(-3.5, 4.4); // pingue-pongue
    caixa(2.74, 0.05, 1.52, mat('#1d4ed8', 0.6), 0, 0.74, 0, g);
    caixa(2.74, 0.003, 0.02, '#ffffff', 0, 0.791, 0, g); caixa(0.02, 0.003, 1.52, '#ffffff', 0, 0.791, 0, g);
    caixa(0.02, 0.15, 1.6, mat('#f8fafc', 0.9, { transparent: true, opacity: 0.8 }), 0, 0.79, 0, g);
    for (const lx of [-1, 1]) caixa(0.06, 0.74, 1.2, PRETO, lx * 1.1, 0, 0, g); }
  { const g = grupo(7.1, 12, -Math.PI / 2); caixa(2.4, 1.0, 0.6, MADEIRA, 0, 0, 0, g, 0.03); caixa(2.5, 0.06, 0.7, mat('#1f2937', 0.3), 0, 1.0, 0, g); // bar
    for (let i = 0; i < 6; i++) cil(0.035, 0.035, 0.3, mat(['#166534', '#7c2d12', '#e5e7eb'][i % 3], 0.15, { transparent: true, opacity: 0.85 }), -0.9 + i * 0.35, 1.06, 0.1, g, 10); }
  for (const z of [11.2, 12.8]) { cil(0.2, 0.2, 0.06, PRETO, 6.2, 0.72, z); cil(0.025, 0.025, 0.72, METAL, 6.2, 0, z, cena, 8); }

  // Comercial e financeiro
  { const g = grupo(14, 13.8, Math.PI); caixa(3, 1.3, 0.04, '#f8fafc', 0, 0.95, 0, g, 0.01); caixa(3.1, 0.05, 0.12, METAL, 0, 0.92, 0.05, g); for (let i = 0; i < 6; i++) caixa(0.3, 0.3, 0.005, mat(['#fde047', '#f9a8d4', '#86efac'][i % 3], 0.9), -1 + i * 0.4, 1.6 + (i % 2) * 0.35, 0.03, g); }
  planta(19.2, 0.8, 1.1, 1); planta(8.8, 13.2, 1, 0);
  tapete(14, 6.8, 9.5, 8.5, ['#cbd5e1', '#475569', '#94a3b8']);

  // ---- detalhes de decoração ----
  const LIVROS = ['#b91c1c', '#1d4ed8', '#15803d', '#ca8a04', '#7c3aed', '#f5f5f4', '#0f766e', '#ea580c'];
  function itensPrateleira(g, w, y, z, ox = 0) {
    let xx = ox - w / 2 + 0.08;
    const fim = ox + w / 2 - 0.12;
    while (xx < fim) {
      const r = rnd();
      if (r > 0.85) { cil(0.06, 0.05, 0.12, '#e7e2d8', xx + 0.06, y, z, g, 12); const f = new THREE.Mesh(new THREE.IcosahedronGeometry(0.11, 1), mat(folhas[Math.floor(rnd() * 4)], 0.85)); f.position.set(xx + 0.06, y + 0.2, z); add(f, g); xx += 0.18; }
      else if (r > 0.75) { cil(0.05, 0.06, 0.18, mat(tom('#d97706', 0.3), 0.3), xx + 0.05, y, z, g, 12); xx += 0.14; }
      else { const lw = 0.035 + rnd() * 0.04, lh = 0.17 + rnd() * 0.1; caixa(lw, lh, 0.16, mat(tom(LIVROS[Math.floor(rnd() * LIVROS.length)], 0.15), 0.7), xx, y, z, g); xx += lw + 0.005; }
    }
  }
  function prateleiraParede(p, x, z, rot, w, y) {
    const g = grupo(x, z, rot);
    caixa(w, 0.04, 0.24, MADEIRA_CLARA, 0, y, 0.24, g, 0.01);
    for (const l of [-1, 1]) caixa(0.03, 0.1, 0.18, PRETO, l * (w / 2 - 0.15), y - 0.1, 0.2, g);
    itensPrateleira(g, w, y + 0.04, 0.24);
    p.decor.push(g);
  }
  function relogio(p, x, z, rot) {
    const g = grupo(x, z, rot);
    const aro = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.05, 32), mat('#1f2937', 0.4)); aro.rotation.x = Math.PI / 2; aro.position.set(0, 2.05, 0.14); add(aro, g);
    const face = new THREE.Mesh(new THREE.CylinderGeometry(0.23, 0.23, 0.052, 32), mat('#fafaf9', 0.4)); face.rotation.x = Math.PI / 2; face.position.set(0, 2.05, 0.145); add(face, g);
    caixa(0.02, 0.15, 0.01, PRETO, 0, 2.05, 0.175, g).rotation.z = 0.9;
    caixa(0.015, 0.2, 0.01, PRETO, 0, 2.05, 0.178, g).rotation.z = -0.4;
    p.decor.push(g);
  }
  function varalDeLuzes(p, x0, x1, z, rot) {
    const g = grupo(0, 0);
    const lampada = mat('#fff3c4', 0.3, { emissive: 0xffc96b, emissiveIntensity: 0.6 });
    for (let x = x0; x <= x1; x += 0.45) {
      const vao = ((x - x0) % 2.7) / 2.7;
      const y = 2.5 - Math.sin(vao * Math.PI) * 0.22;
      const l = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 8), lampada);
      if (rot === 0) l.position.set(x, y, z + 0.16); else l.position.set(z + (rot > 0 ? 0.16 : -0.16), y, x);
      g.add(l);
    }
    luzesInternas.push({ mesh: g.children[0] });
    p.decor.push(g);
  }
  function painelPerfurado(p, x, z, rot) {
    const g = grupo(x, z, rot);
    const furos = texCanvas(256, (c, n) => { c.fillStyle = '#d9d4cc'; c.fillRect(0, 0, n, n); c.fillStyle = '#8f877b'; for (let i = 8; i < n; i += 16) for (let j = 8; j < n; j += 16) { c.beginPath(); c.arc(i, j, 2.4, 0, Math.PI * 2); c.fill(); } }, [2, 1.2]);
    caixa(2.2, 1.3, 0.03, mat('#ffffff', 0.8, { map: furos }), 0, 1.1, 0.13, g);
    for (const [px, py, pw] of [[-0.55, 1.35, 0.7], [0.5, 1.75, 0.8], [0.45, 1.25, 0.6]]) {
      caixa(pw, 0.03, 0.18, MADEIRA_CLARA, px, py, 0.23, g);
      itensPrateleira(g, pw, py + 0.03, 0.23, px);
    }
    p.decor.push(g);
  }
  function nichos(x, z, rot) {
    const g = grupo(x, z, rot);
    caixa(1.5, 1.05, 0.4, mat('#f1ede6', 0.6), 0, 0, 0, g, 0.015);
    caixa(1.56, 0.04, 0.44, MADEIRA_CLARA, 0, 1.05, 0, g, 0.01);
    for (let i = 0; i < 3; i++) for (let j = 0; j < 2; j++) {
      const cx = -0.5 + i * 0.5, cy = 0.06 + j * 0.5;
      caixa(0.44, 0.44, 0.02, mat('#d8d2c8', 0.7), cx, cy, 0.17, g);
      if (rnd() > 0.4) itensPrateleira(g, 0.4, cy + 0.01, 0.05, cx);
    }
    for (let i = 0; i < 3; i++) caixa(0.32, 0.05 + i * 0.002, 0.24, mat(tom('#3b82f6', 0.5), 0.6), -0.3, 1.09 + i * 0.05, 0, g);
    const vela = cil(0.07, 0.07, 0.1, '#fef3c7', 0.4, 1.09, 0, g, 14);
    vela.material = mat('#fef3c7', 0.6, { emissive: 0xffb347, emissiveIntensity: 0.15 });
  }
  function pufe(x, z, cor) {
    const p1 = new THREE.Mesh(new THREE.SphereGeometry(0.36, 24, 16), mat(cor, 0.95));
    p1.scale.set(1, 0.42, 1); p1.position.set(x, 0.16, z); add(p1);
    const p2 = p1.clone(); p2.position.y = 0.42; p2.scale.set(0.95, 0.4, 0.95); add(p2);
  }
  function luminariaMesa(x, y, z) {
    const g = grupo(x, z, rnd() * Math.PI, y);
    cil(0.08, 0.09, 0.02, PRETO, 0, 0, 0, g, 16);
    const haste = caixa(0.02, 0.38, 0.02, PRETO, 0, 0.02, 0, g); haste.rotation.z = 0.25;
    const cupula = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.13, 18, 1, true), mat('#f59e0b', 0.5, { emissive: 0xffc46b, emissiveIntensity: 0.2, side: THREE.DoubleSide }));
    cupula.position.set(-0.09, 0.42, 0); cupula.rotation.z = -0.6; add(cupula, g);
    luzesInternas.push({ mesh: cupula });
  }

  prateleiraParede(norte, -14.4, -14, 0, 1.0, 1.55);
  prateleiraParede(norte, -9.4, -14, 0, 1.0, 1.75);
  prateleiraParede(oeste, -20, 3.1, Math.PI / 2, 1.2, 1.55);
  prateleiraParede(oeste, -20, 11.5, Math.PI / 2, 1.6, 1.65);
  prateleiraParede(leste, 20, -7, -Math.PI / 2, 1.6, 1.6);
  relogio(norte, -6.2, -14, 0);
  varalDeLuzes(norte, -7.5, 19.5, -14, 0);
  painelPerfurado(leste, 20, 7, -Math.PI / 2);
  nichos(-7.55, 10.2, Math.PI / 2);
  nichos(19.55, 1.8, -Math.PI / 2);
  pufe(-1.6, 8.6, '#e0a64e'); pufe(1.6, 8.6, '#8fae7a');
  pufe(18.6, 12.7, '#d97757');
  planta(-6.2, 13.3, 1.4, 2); planta(5.4, 0.8, 1.2, 1); planta(-19.3, 7.5, 1.2, 0); planta(12.2, 13.3, 1.1, 2);
  for (const [x, z] of [[-14, -9], [-4.5, -10.5], [5.5, -10.5], [15.5, -5], [10.5, 4], [17.5, 9.5]]) luminariaMesa(x - 0.68, 0.78, z + 0.28);

  // ---- dia e noite ----
  function definirNoite(noite) {
    cena.background = noite ? ceuNoite : ceuDia;
    cena.fog.color.set(noite ? 0x0b1020 : 0xcfe0f0);
    hemi.intensity = noite ? 0.25 : 1.1;
    hemi.color.set(noite ? 0x6677aa : 0xcfe4ff);
    sol.intensity = noite ? 0.35 : 2.6;
    sol.color.set(noite ? 0x9fb4ff : 0xfff0d8);
    for (const l of luzesInternas) {
      if (l.luz) l.luz.intensity = noite ? 30 : 6;
      if (l.mesh) l.mesh.material.emissiveIntensity = noite ? 1.6 : 0.3;
    }
    vidro.emissiveIntensity = noite ? 0.05 : 0.35;
  }

  // ---- paredes abaixam conforme a câmera ----
  const dir = new THREE.Vector2();
  function atualizar(camera, andando, dt) {
    dir.set(camera.position.x, camera.position.z).normalize();
    const k = Math.min(1, dt * 7);
    for (const p of paredes) {
      let alvo = 1;
      if (!andando) alvo = p.normal ? (p.normal.dot(dir) > 0.2 ? 0.36 : 1) : 0.4;
      p.escala += (alvo - p.escala) * k;
      p.corpo.scale.y = p.escala;
      for (const m of p.paineis) m.scale.y = p.escala;
      p.topo.position.y = ALT * p.escala + 0.02;
      const inteira = p.escala > 0.97;
      for (const d of p.decor) d.visible = inteira;
    }
  }

  return { cena, mesa, cadeiraEscritorio, colisores, atualizar, definirNoite, telaCerebro };
}
