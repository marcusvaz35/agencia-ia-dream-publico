// Escritório high-tech compacto: cada agente tem a sua sala de vidro, uma central no meio (mesa holográfica,
// sofás, café) e a sala do gerente com a TV de 100" do Segundo Cérebro. Paredes externas abaixam (cutaway).
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const SALAS = {}; // preenchido por criarMundo: uma sala por agente + 'central'

const RW = 4.2, ALTURA = 2.7;
const ZN0 = -9.2, ZN1 = -4.8, ZS0 = 4.8, ZS1 = 9.2; // fileira norte / fileira sul
const XM0 = -18.4, X0 = -12; // sala do gerente começa em XM0; a central em X0

export const mat = (cor, rug = 0.6, met = 0, extra = {}) => new THREE.MeshStandardMaterial({ color: cor, roughness: rug, metalness: met, ...extra });

function canvasTex(w, h, desenhar, repetir) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  desenhar(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repetir) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repetir); }
  return t;
}
const gradeTex = (fundo, linha, rep) => canvasTex(256, 256, (g, w, h) => {
  g.fillStyle = fundo; g.fillRect(0, 0, w, h);
  g.strokeStyle = linha; g.lineWidth = 3; g.strokeRect(0, 0, w, h);
  g.lineWidth = 1; g.globalAlpha = 0.45;
  for (let i = 1; i < 4; i++) { g.beginPath(); g.moveTo(i * w / 4, 0); g.lineTo(i * w / 4, h); g.moveTo(0, i * h / 4); g.lineTo(w, i * h / 4); g.stroke(); }
}, rep);

export function criarMundo(equipe) {
  const cena = new THREE.Scene();
  const neon = [], luzes = [], paredes = [], colisores = [], animados = [], luzesInternas = [];
  const add = (o, p = cena) => { p.add(o); return o; };
  const grupo = (x, z, rot = 0, y = 0) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rot; cena.add(g); return g; };
  // y = base da peça
  const caixa = (w, h, d, m, x, y, z, p = cena, sombra = true) => {
    const me = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
    me.position.set(x, y + h / 2, z); me.castShadow = sombra; me.receiveShadow = true; p.add(me); return me;
  };
  const caixaR = (w, h, d, m, x, y, z, p = cena, r = 0.05) => {
    const me = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, r), m);
    me.position.set(x, y + h / 2, z); me.castShadow = true; me.receiveShadow = true; p.add(me); return me;
  };
  const cil = (r1, r2, h, m, x, y, z, p = cena, seg = 28) => {
    const me = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), m);
    me.position.set(x, y + h / 2, z); me.castShadow = true; me.receiveShadow = true; p.add(me); return me;
  };
  const neonMat = (cor) => { const m = new THREE.MeshStandardMaterial({ color: cor, emissive: cor, emissiveIntensity: 1.5, roughness: 0.4 }); neon.push(m); return m; };
  const colisor = (x, z, w, d) => colisores.push({ x0: x - w / 2, x1: x + w / 2, z0: z - d / 2, z1: z + d / 2 });

  const PRETO = mat('#0f1626', 0.5, 0.3), CINZA = mat('#243049', 0.45, 0.4), METAL = mat('#9aa7bd', 0.3, 0.8);
  const vidro = new THREE.MeshStandardMaterial({ color: 0x8fd3ff, transparent: true, opacity: 0.16, roughness: 0.05, metalness: 0.1, depthWrite: false, side: THREE.DoubleSide });

  // ---------- medidas ----------
  const n = equipe.length;
  const colunas = Math.max(1, Math.ceil((n - 1) / 2));
  const XF = X0 + colunas * RW; // fim da central
  const cxCentral = (X0 + XF) / 2;
  const limites = { x0: XM0, x1: XF, z0: ZN0, z1: ZS1 };

  // ---------- chão e céu ----------
  const ceuDia = new THREE.Color(0xcfe0f2), ceuNoite = new THREE.Color(0x070b18);
  cena.background = ceuDia.clone();
  cena.fog = new THREE.Fog(0xcfe0f2, 70, 190);
  const chaoFora = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), mat('#9db0c6', 0.95));
  chaoFora.rotation.x = -Math.PI / 2; chaoFora.position.y = -0.03; chaoFora.receiveShadow = true; cena.add(chaoFora);
  const gradeFora = new THREE.Mesh(new THREE.PlaneGeometry(600, 600), new THREE.MeshBasicMaterial({ map: gradeTex('rgba(0,0,0,0)', 'rgba(56,189,248,.35)', [150, 150]), transparent: true, opacity: 0.18, depthWrite: false }));
  gradeFora.rotation.x = -Math.PI / 2; gradeFora.position.y = -0.02; cena.add(gradeFora);
  const piso = (x0, z0, x1, z1, cor, rep, y = 0.0) => {
    const w = x1 - x0, d = z1 - z0;
    const t = gradeTex(cor, 'rgba(56,189,248,.55)', [Math.max(1, Math.round(w / 2)), Math.max(1, Math.round(d / 2))]);
    const me = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ map: t, roughness: 0.35, metalness: 0.25 }));
    me.rotation.x = -Math.PI / 2; me.position.set((x0 + x1) / 2, y + 0.005, (z0 + z1) / 2); me.receiveShadow = true; cena.add(me); return me;
  };
  piso(X0, -4.8, XF, 4.8, '#1f2b4d');
  piso(XM0, -4.8, X0, 4.8, '#2d2350');

  // ---------- paredes ----------
  function parede(x0, z0, x1, z1, { vid = false, normal = null, cor = '#38bdf8', alt = ALTURA } = {}) {
    const horiz = z0 === z1;
    const comp = Math.abs(horiz ? x1 - x0 : z1 - z0);
    if (comp < 0.05) return null;
    const esp = vid ? 0.07 : 0.22;
    const w = horiz ? comp : esp, d = horiz ? esp : comp;
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    const g = grupo(cx, cz);
    if (vid) {
      const v = new THREE.Mesh(new THREE.BoxGeometry(w, alt, d), vidro); v.position.y = alt / 2; g.add(v);
      caixa(w + 0.02, 0.1, d + 0.02, PRETO, 0, 0, 0, g, false);
      caixa(w, 0.05, d + 0.04, neonMat(cor), 0, alt - 0.05, 0, g, false);
    } else {
      caixa(w, alt, d, mat('#1b2438', 0.55, 0.3), 0, 0, 0, g);
      caixa(w + 0.02, 0.04, d + 0.02, neonMat(cor), 0, alt * 0.55, 0, g, false);
      caixa(w + 0.02, 0.06, d + 0.02, PRETO, 0, alt - 0.06, 0, g, false);
    }
    colisor(cx, cz, w, d);
    if (normal) paredes.push({ g, normal, cx, cz, escala: 1 });
    return g;
  }
  // parede horizontal com porta (vão) no centro `portaX`
  function paredeComPorta(xa, xb, z, portaX, larg, opts) {
    parede(xa, z, portaX - larg / 2, z, opts); parede(portaX + larg / 2, z, xb, z, opts);
  }

  // contorno externo (opacas, abaixam quando a câmera está do lado de fora)
  parede(X0, ZN0, XF, ZN0, { normal: new THREE.Vector2(0, -1) });
  parede(X0, ZS1, XF, ZS1, { normal: new THREE.Vector2(0, 1) });
  parede(X0, ZN0, X0, ZN1, { normal: new THREE.Vector2(-1, 0) });
  parede(X0, ZS0, X0, ZS1, { normal: new THREE.Vector2(-1, 0) });
  parede(XF, ZN0, XF, ZN1, { normal: new THREE.Vector2(1, 0) });
  parede(XF, ZS0, XF, ZS1, { normal: new THREE.Vector2(1, 0) });
  parede(XM0, -4.8, X0, -4.8, { normal: new THREE.Vector2(0, -1), cor: '#a78bfa' });
  parede(XM0, 4.8, X0, 4.8, { normal: new THREE.Vector2(0, 1), cor: '#a78bfa' });
  parede(XM0, -4.8, XM0, 4.8, { normal: new THREE.Vector2(-1, 0), cor: '#a78bfa' });
  // sala do gerente → central (vidro com porta)
  parede(X0, -4.8, X0, -0.75, { vid: true, cor: '#f59e0b' }); parede(X0, 0.75, X0, 4.8, { vid: true, cor: '#f59e0b' });
  // entrada da central (vidro com vão)
  parede(XF, -4.8, XF, -1.25, { vid: true, normal: null, cor: '#38bdf8' }); parede(XF, 1.25, XF, 4.8, { vid: true, cor: '#38bdf8' });
  // divisórias entre as salas
  for (let c = 1; c < colunas; c++) {
    const x = X0 + c * RW;
    parede(x, ZN0, x, ZN1, { vid: true }); parede(x, ZS0, x, ZS1, { vid: true });
  }

  // ---------- salas dos agentes ----------
  const salas = {};
  function telaMonitor(cor, icone) {
    return canvasTex(256, 160, (g, w, h) => {
      g.fillStyle = '#06101f'; g.fillRect(0, 0, w, h);
      g.fillStyle = cor; g.fillRect(0, 0, w, 16);
      g.globalAlpha = 0.55;
      for (let i = 0; i < 6; i++) g.fillRect(14, 30 + i * 18, 40 + ((i * 53) % 150), 6);
      g.globalAlpha = 1; g.font = '54px sans-serif'; g.textAlign = 'center'; g.fillText(icone || '•', w - 56, h / 2 + 18);
    });
  }
  function placa(texto, cor) {
    return canvasTex(512, 96, (g, w, h) => {
      g.fillStyle = 'rgba(8,12,24,.88)'; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 18); g.fill();
      g.strokeStyle = cor; g.lineWidth = 4; g.stroke();
      g.fillStyle = '#ffffff'; g.font = '700 38px Inter, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.fillText(texto.toUpperCase(), w / 2, h / 2 + 2);
    });
  }
  function posto(x, z, cor, icone, larg = 1.5, p = cena) { // agente senta em (x,z) olhando +z; mesa 0,8 m à frente
    const corC = new THREE.Color(cor);
    const mesa = new THREE.Group(); mesa.position.set(x, 0, z + 0.8); p.add(mesa);
    caixaR(larg, 0.05, 0.78, CINZA, 0, 0.72, 0, mesa, 0.02);
    caixa(larg - 0.04, 0.02, 0.02, neonMat(cor), 0, 0.745, 0.38, mesa, false);
    for (const lx of [-1, 1]) caixa(0.05, 0.72, 0.62, PRETO, lx * (larg / 2 - 0.08), 0, 0, mesa);
    caixa(0.05, 0.22, 0.05, METAL, 0, 0.77, 0.05, mesa);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 0.54), new THREE.MeshBasicMaterial({ map: telaMonitor(cor, icone), toneMapped: false }));
    tela.rotation.y = Math.PI; tela.position.set(0, 1.17, 0.02); mesa.add(tela);
    caixa(0.92, 0.6, 0.03, PRETO, 0, 0.87, 0.045, mesa);
    caixa(0.5, 0.012, 0.16, mat('#0b1020', 0.6), 0, 0.77, -0.2, mesa);
    const cad = new THREE.Group(); cad.position.set(x, 0, z); p.add(cad);
    cil(0.05, 0.28, 0.06, PRETO, 0, 0.02, 0, cad, 5);
    cil(0.03, 0.03, 0.38, METAL, 0, 0.08, 0, cad, 8);
    caixaR(0.5, 0.07, 0.48, mat(corC.clone().multiplyScalar(0.55), 0.55), 0, 0.46, 0, cad, 0.03);
    caixaR(0.48, 0.52, 0.07, mat(corC.clone().multiplyScalar(0.55), 0.55), 0, 0.54, -0.25, cad, 0.03);
    colisor(x, z + 0.8, larg, 0.8);
  }
  function planta(x, z, s = 1, p = cena) {
    const g = new THREE.Group(); g.position.set(x, 0, z); p.add(g);
    cil(0.2 * s, 0.16 * s, 0.34 * s, PRETO, 0, 0, 0, g, 16);
    cil(0.205 * s, 0.205 * s, 0.025, neonMat('#22d3ee'), 0, 0.3 * s, 0, g, 16);
    for (let i = 0; i < 4; i++) {
      const f = new THREE.Mesh(new THREE.ConeGeometry(0.12 * s, 0.75 * s, 5), mat(i % 2 ? '#1f9d6a' : '#2dd4bf', 0.7));
      f.position.set(Math.cos(i * 1.6) * 0.1 * s, 0.7 * s, Math.sin(i * 1.6) * 0.1 * s);
      f.rotation.set(Math.sin(i * 2.1) * 0.35, 0, Math.cos(i * 1.3) * 0.35); f.castShadow = true; g.add(f);
    }
    colisor(x, z, 0.5 * s, 0.5 * s);
  }
  function orbe(x, z, cor, p = cena) {
    const g = new THREE.Group(); g.position.set(x, 0, z); p.add(g);
    cil(0.14, 0.2, 0.7, PRETO, 0, 0, 0, g, 16);
    const o = new THREE.Mesh(new THREE.IcosahedronGeometry(0.17, 1), new THREE.MeshStandardMaterial({ color: cor, emissive: cor, emissiveIntensity: 1.2, wireframe: true }));
    neon.push(o.material); o.position.y = 0.98; g.add(o);
    animados.push((t) => { o.rotation.y = t * 0.8; o.position.y = 0.98 + Math.sin(t * 1.6) * 0.03; });
    colisor(x, z, 0.4, 0.4);
  }
  function sofa(x, z, rot, cor, larg = 2.2) {
    const g = grupo(x, z, rot);
    caixaR(larg, 0.34, 0.8, mat('#2b3550', 0.7), 0, 0.1, 0, g, 0.08);
    caixaR(larg, 0.5, 0.2, mat('#2b3550', 0.7), 0, 0.44, -0.34, g, 0.08);
    for (const lx of [-1, 1]) caixaR(0.16, 0.46, 0.8, mat('#2b3550', 0.7), lx * (larg / 2 - 0.08), 0.1, 0, g, 0.05);
    caixa(larg - 0.3, 0.025, 0.04, neonMat(cor), 0, 0.12, 0.4, g, false);
    const w = Math.abs(Math.cos(rot)) > 0.5 ? larg : 0.9, d = Math.abs(Math.cos(rot)) > 0.5 ? 0.9 : larg;
    colisor(x, z, w, d);
    return g;
  }

  // posições das salas
  equipe.forEach((ag, i) => {
    let s;
    if (i === 0) { // gerente: sala grande à esquerda
      s = { x0: XM0, x1: X0, z0: -4.8, z1: 4.8, cx: (XM0 + X0) / 2, cz: 0, gerente: true,
        assento: { x: -15.4, z: -3.3, rot: 0 }, lado: { x: -13.5, z: -3.3 },
        porta: { dentro: { x: -12.9, z: 0 }, fora: { x: -11.1, z: 0 } } };
    } else {
      const k = i - 1, norte = k < colunas, c = norte ? k : k - colunas;
      const x0 = X0 + c * RW, cx = x0 + RW / 2;
      const z0 = norte ? ZN0 : ZS0, z1 = norte ? ZN1 : ZS1;
      const zAss = norte ? -8.2 : 5.9;
      s = { x0, x1: x0 + RW, z0, z1, cx, cz: (z0 + z1) / 2, norte,
        assento: { x: cx - 0.6, z: zAss, rot: 0 }, lado: { x: cx + 0.55, z: zAss },
        porta: norte ? { dentro: { x: cx, z: -5.5 }, fora: { x: cx, z: -4.0 } } : { dentro: { x: cx, z: 5.45 }, fora: { x: cx, z: 4.0 } } };
    }
    salas[ag.slug] = s;
    SALAS[ag.slug] = { nome: `Sala — ${ag.nome}`, x0: s.x0, x1: s.x1, z0: s.z0, z1: s.z1 };
  });
  SALAS.central = { nome: 'Central', x0: X0, x1: XF, z0: -4.8, z1: 4.8 };

  equipe.forEach((ag, i) => {
    const s = salas[ag.slug];
    if (s.gerente) {
      posto(s.assento.x, s.assento.z, ag.cor, ag.icone, 2.2);
      // monitores laterais da mesa do gerente
      for (const lx of [-1.05, 1.05]) {
        const m = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.38), new THREE.MeshBasicMaterial({ map: telaMonitor(ag.cor, '📊'), toneMapped: false }));
        m.rotation.y = Math.PI + lx * -0.35; m.position.set(s.assento.x + lx, 1.12, s.assento.z + 0.85); add(m);
      }
      sofa(-14.1, 0.2, Math.PI / 2, '#a78bfa', 2.4);
      caixaR(0.7, 0.34, 1.2, CINZA, -15.4, 0, 0.2, cena, 0.04); colisor(-15.4, 0.2, 0.7, 1.2);
      planta(-12.8, -4.2, 1.2); planta(-12.8, 4.2, 1.2); planta(-17.8, 4.2, 1.1);
      orbe(-17.6, -4.2, ag.cor);
      return;
    }
    // sala comum
    const corPiso = new THREE.Color('#1f2b4d').lerp(new THREE.Color(ag.cor), 0.12).getStyle();
    piso(s.x0, s.z0, s.x1, s.z1, corPiso);
    posto(s.assento.x, s.assento.z, ag.cor, ag.icone);
    const zFundo = s.norte ? ZN0 + 0.45 : ZS1 - 0.45;
    planta(s.cx + 1.55, zFundo, 0.9);
    orbe(s.cx - 1.65, s.norte ? -5.6 : 8.6, ag.cor);
    // soleira de neon na porta e placa com o nome
    const zPorta = s.norte ? -4.8 : 4.8;
    caixa(1.4, 0.02, 0.07, neonMat(ag.cor), s.cx, 0, zPorta, cena, false);
    paredeComPorta(s.x0, s.x1, zPorta, s.cx, 1.3, { vid: true, cor: ag.cor });
    const placaM = new THREE.Mesh(new THREE.PlaneGeometry(1.9, 0.36), new THREE.MeshBasicMaterial({ map: placa(ag.nome, ag.cor), transparent: true, toneMapped: false, side: THREE.DoubleSide }));
    placaM.position.set(s.cx, 2.2, zPorta + 0.07); cena.add(placaM);
  });

  // ---------- central ----------
  // mesa holográfica
  { const g = grupo(cxCentral, 0);
    cil(0.95, 1.05, 0.46, PRETO, 0, 0, 0, g, 40);
    cil(0.9, 0.9, 0.03, neonMat('#22d3ee'), 0, 0.46, 0, g, 40);
    const anel = new THREE.Mesh(new THREE.TorusGeometry(1.18, 0.02, 8, 72), neonMat('#22d3ee')); anel.rotation.x = Math.PI / 2; anel.position.y = 0.04; g.add(anel);
    const ico = new THREE.Mesh(new THREE.IcosahedronGeometry(0.5, 1), new THREE.MeshStandardMaterial({ color: '#67e8f9', emissive: '#22d3ee', emissiveIntensity: 1.4, wireframe: true })); neon.push(ico.material); ico.position.y = 1.35; g.add(ico);
    const r1 = new THREE.Mesh(new THREE.TorusGeometry(0.72, 0.012, 6, 60), neonMat('#a78bfa')); r1.position.y = 1.35; g.add(r1);
    const r2 = new THREE.Mesh(new THREE.TorusGeometry(0.62, 0.012, 6, 60), neonMat('#f472b6')); r2.position.y = 1.35; g.add(r2);
    animados.push((t) => { ico.rotation.y = t * 0.7; ico.rotation.x = t * 0.35; r1.rotation.x = t * 0.9; r2.rotation.y = t * 1.1; r2.rotation.x = 1.2; ico.position.y = r1.position.y = r2.position.y = 1.35 + Math.sin(t * 1.3) * 0.05; });
    colisor(cxCentral, 0, 2.1, 2.1); }
  // lounge: dois sofás voltados para a mesa
  sofa(cxCentral - 4.2, 0, Math.PI / 2, '#22d3ee', 2.4);
  sofa(cxCentral + 4.2, 0, -Math.PI / 2, '#f472b6', 2.4);
  // bar de café junto à parede leste
  { const g = grupo(XF - 0.75, -3.0);
    caixaR(0.62, 0.95, 2.6, CINZA, 0, 0, 0, g, 0.05);
    caixa(0.66, 0.04, 2.64, neonMat('#f59e0b'), 0, 0.95, 0, g, false);
    cil(0.12, 0.12, 0.34, METAL, 0, 0.99, -0.7, g, 16); cil(0.07, 0.07, 0.1, PRETO, 0.02, 0.99, 0.2, g, 12);
    colisor(XF - 0.75, -3.0, 0.7, 2.7); }
  // rack de servidores com luzes
  { const g = grupo(cxCentral + 5.0, -3.6);
    caixa(0.9, 1.9, 0.6, PRETO, 0, 0, 0, g);
    for (let i = 0; i < 9; i++) caixa(0.7, 0.04, 0.02, neonMat(i % 3 === 0 ? '#22c55e' : '#38bdf8'), 0, 0.2 + i * 0.19, 0.31, g, false);
    colisor(cxCentral + 5.0, -3.6, 0.9, 0.6); }
  planta(cxCentral - 6.2, -3.6, 1.2); planta(cxCentral - 6.2, 3.6, 1.2); planta(XF - 1.0, 3.8, 1.1);
  // faixas de luz no piso
  for (const z of [-3.3, 3.3]) { const f = new THREE.Mesh(new THREE.PlaneGeometry(XF - X0 - 1.4, 0.07), new THREE.MeshBasicMaterial({ color: '#22d3ee' })); f.rotation.x = -Math.PI / 2; f.position.set(cxCentral, 0.012, z); cena.add(f); neon.push(f.material); f.material.emissiveIntensity = 1; }
  // pilares de luz do lado de fora
  for (const [x, z] of [[XM0 - 2.5, -6], [XM0 - 2.5, 6], [XF + 3, -7], [XF + 3, 7]]) {
    cil(0.08, 0.08, 4.2, neonMat('#38bdf8'), x, 0, z, cena, 8);
  }

  // ---------- TV de 100" do Segundo Cérebro (parede oeste da sala do gerente) ----------
  const telaCerebro = (() => {
    const canvas = document.createElement('canvas'); canvas.width = 1280; canvas.height = 720;
    const textura = new THREE.CanvasTexture(canvas); textura.colorSpace = THREE.SRGBColorSpace; textura.anisotropy = 8;
    const W = 2.21, H = 1.245, y = 1.75;
    const g = grupo(XM0 + 0.12, 0, Math.PI / 2); // virada para +x
    caixa(W + 0.1, H + 0.1, 0.07, PRETO, 0, y - (H + 0.1) / 2, 0.04, g, false);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(W, H), new THREE.MeshBasicMaterial({ map: textura, toneMapped: false }));
    tela.position.set(0, y, 0.085); g.add(tela);
    caixa(W + 0.12, 0.03, 0.09, neonMat('#a78bfa'), 0, y + H / 2 + 0.05, 0.04, g, false);
    caixa(1.8, 0.05, 0.34, PRETO, 0, 0.42, 0.22, g); caixa(1.8, 0.04, 0.34, CINZA, 0, 0.76, 0.22, g);
    return { canvas, textura };
  })();

  // ---------- luzes ----------
  const hemi = new THREE.HemisphereLight(0xdbe9ff, 0x2a3350, 1.0); cena.add(hemi);
  const sol = new THREE.DirectionalLight(0xffffff, 2.2);
  sol.position.set(14, 26, 18); sol.castShadow = true;
  sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, { left: -26, right: 26, top: 18, bottom: -18, near: 1, far: 70 });
  sol.shadow.bias = -0.0004; cena.add(sol);
  for (const [x, z] of [[cxCentral, 0], [cxCentral - 6, 0], [cxCentral + 6, 0], [-15, 0]]) {
    const l = new THREE.PointLight(0x7dd3fc, 0, 12, 1.6); l.position.set(x, 2.4, z); cena.add(l); luzes.push(l);
  }

  function definirNoite(noite) {
    cena.background.copy(noite ? ceuNoite : ceuDia);
    cena.fog.color.copy(noite ? ceuNoite : ceuDia);
    hemi.intensity = noite ? 0.35 : 1.35;
    sol.intensity = noite ? 0.25 : 2.2;
    sol.color.set(noite ? 0x8fa6ff : 0xffffff);
    chaoFora.material.color.set(noite ? '#0c1322' : '#9db0c6');
    for (const m of neon) m.emissiveIntensity = noite ? 2.4 : 1.4;
    for (const l of luzes) l.intensity = noite ? 22 : 9;
    vidro.opacity = noite ? 0.1 : 0.16;
  }
  definirNoite(false);

  // ---------- por quadro: paredes de fora abaixam quando a câmera está atrás delas ----------
  function atualizar(camera, dt, t) {
    const k = Math.min(1, dt * 7);
    for (const p of paredes) {
      const fora = (camera.position.x - p.cx) * p.normal.x + (camera.position.z - p.cz) * p.normal.y > 0.3;
      const alvo = fora ? 0.16 : 1;
      p.escala += (alvo - p.escala) * k;
      p.g.scale.y = p.escala;
    }
    for (const f of animados) f(t);
  }

  // ---------- pontos de passeio na central ----------
  const pois = [
    { x: cxCentral - 1.7, z: 1.2, rot: Math.atan2(1.7, -1.2) },
    { x: cxCentral + 1.7, z: -1.2, rot: Math.atan2(-1.7, 1.2) },
    { x: cxCentral + 1.5, z: 1.5, rot: Math.atan2(-1.5, -1.5) },
    { x: cxCentral - 1.5, z: -1.5, rot: Math.atan2(1.5, 1.5) },
    { x: XF - 1.7, z: -3.0, rot: Math.PI / 2, nome: 'café' },
    { x: XF - 1.6, z: 2.6, rot: Math.PI / 2, nome: 'janela' },
    { x: cxCentral + 3.8, z: -3.1, rot: Math.PI, nome: 'servidores' },
    { x: cxCentral - 4.2, z: -0.45, rot: Math.PI / 2, sentar: true },
    { x: cxCentral - 4.2, z: 0.45, rot: Math.PI / 2, sentar: true },
    { x: cxCentral + 4.2, z: -0.45, rot: -Math.PI / 2, sentar: true },
    { x: cxCentral + 4.2, z: 0.45, rot: -Math.PI / 2, sentar: true },
  ];

  return { cena, colisores, salas, pois, atualizar, definirNoite, telaCerebro, limites, centro: new THREE.Vector3((XM0 + XF) / 2, 0, 0) };
}
