// Prédio de andares: térreo (recepção), um andar por agente (do 1º para cima), cobertura maior do gerente no topo.
// Escada em "U" na lateral direita; paredes da frente de vidro (casa de boneca); TV de 100" do Segundo Cérebro na cobertura.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

export const SALAS = {}; // preenchido por criarMundo
export const NIVEL_H = 3.2;
const H = NIVEL_H, ALT_COB = 4.4;
const XL = -6, XP = 4.2, XE = 6, ZB = -4, ZF = 4;   // esquerda, partição da escada, direita, fundo, frente
const CX0 = -9, CX1 = 9, CZ0 = -5.5, CZ1 = 5.5;     // cobertura (maior)
const FAIXA = [{ x0: 4.2, x1: 5.1, xc: 4.65 }, { x0: 5.1, x1: 6.0, xc: 5.55 }]; // duas pistas da escada
const ZV = 2.8; // meio-comprimento de cada lance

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

// pouso de cada nível (onde fica a porta da escada): o lance L começa no lado -z se L é par, +z se é ímpar
export const zPouso = (L) => (L === 0 ? -3.4 : ((L - 1) % 2 === 0 ? 3.4 : -3.4));

export function criarMundo(equipe) {
  const cena = new THREE.Scene();
  const neon = [], paredes = [], animados = [];
  const n = equipe.length;               // nível do topo = n (cobertura); térreo = 0
  const TOPO = n;
  const colisoresPorNivel = Array.from({ length: TOPO + 1 }, () => []);
  const grupo = (x, z, rot = 0, y = 0, p = cena) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rot; p.add(g); return g; };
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
  const colisor = (L, x, z, w, d) => colisoresPorNivel[L].push({ x0: x - w / 2, x1: x + w / 2, z0: z - d / 2, z1: z + d / 2 });

  const PRETO = mat('#0f1626', 0.5, 0.3), CINZA = mat('#243049', 0.45, 0.4), METAL = mat('#9aa7bd', 0.3, 0.8);
  const LAJE = mat('#161e33', 0.6, 0.3), PAREDE = mat('#1b2438', 0.55, 0.3);
  const vidro = new THREE.MeshStandardMaterial({ color: 0x8fd3ff, transparent: true, opacity: 0.14, roughness: 0.05, metalness: 0.1, depthWrite: false, side: THREE.DoubleSide });

  // ---------- céu, chão e cidade ao fundo ----------
  const ceuDia = new THREE.Color(0xcfe0f2), ceuNoite = new THREE.Color(0x070b18);
  cena.background = ceuDia.clone();
  cena.fog = new THREE.Fog(0xcfe0f2, 110, 560);
  const chaoFora = new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400), mat('#9db0c6', 0.95));
  chaoFora.rotation.x = -Math.PI / 2; chaoFora.position.y = -0.7; chaoFora.receiveShadow = true; cena.add(chaoFora);
  const praca = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), new THREE.MeshStandardMaterial({ map: gradeTex('#141c30', 'rgba(56,189,248,.55)', [30, 20]), roughness: 0.4, metalness: 0.25 }));
  praca.rotation.x = -Math.PI / 2; praca.position.set(0, -0.3, 6); praca.receiveShadow = true; cena.add(praca);
  for (let i = 0; i < 26; i++) { // prédios distantes, só silhueta com faixas acesas
    const w = 6 + (i * 7) % 9, d = 6 + (i * 5) % 8, alt = 14 + (i * 37) % 30;
    const x = -150 + i * 12 + ((i * 13) % 7), z = -95 - ((i * 17) % 45);
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, alt, d), mat('#1a2236', 0.7, 0.2, { emissive: '#0b3a55', emissiveIntensity: 0.25 }));
    m.position.set(x, alt / 2 - 0.3, z); cena.add(m);
    const f = new THREE.Mesh(new THREE.BoxGeometry(w + 0.05, 0.25, d + 0.05), neonMat(i % 3 ? '#38bdf8' : '#a78bfa')); f.position.set(x, alt * (0.35 + (i % 4) * 0.12), z); cena.add(f);
  }

  // ---------- peças ----------
  function parede(x0, z0, x1, z1, { y = 0, nivel = 0, vid = false, normal = null, cor = '#38bdf8', alt = H - 0.3 } = {}) {
    const horiz = z0 === z1;
    const comp = Math.abs(horiz ? x1 - x0 : z1 - z0);
    if (comp < 0.05) return null;
    const esp = vid ? 0.07 : 0.22;
    const w = horiz ? comp : esp, d = horiz ? esp : comp;
    const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
    const g = grupo(cx, cz, 0, y);
    if (vid) {
      const v = new THREE.Mesh(new THREE.BoxGeometry(w, alt, d), vidro); v.position.y = alt / 2; g.add(v);
      caixa(w + 0.02, 0.08, d + 0.02, PRETO, 0, 0, 0, g, false);
      caixa(w, 0.05, d + 0.04, neonMat(cor), 0, alt - 0.05, 0, g, false);
    } else {
      caixa(w, alt, d, PAREDE, 0, 0, 0, g, false);
      caixa(w + 0.02, 0.04, d + 0.02, neonMat(cor), 0, alt * 0.55, 0, g, false);
    }
    colisor(nivel, cx, cz, w, d);
    if (normal) paredes.push({ g, normal, cx, cz, escala: 1 });
    return g;
  }
  const laje = (x0, x1, z0, z1, y, cor) => {
    if (x1 - x0 < 0.05 || z1 - z0 < 0.05) return;
    caixa(x1 - x0, 0.3, z1 - z0, LAJE, (x0 + x1) / 2, y - 0.3, (z0 + z1) / 2, cena, false);
    if (cor) caixa(x1 - x0, 0.05, 0.08, neonMat(cor), (x0 + x1) / 2, y - 0.2, z1, cena, false); // friso neon na borda da frente
  };
  const pisoTinto = (x0, x1, z0, z1, y, cor) => {
    const t = gradeTex(new THREE.Color('#1f2b4d').lerp(new THREE.Color(cor), 0.14).getStyle(), 'rgba(56,189,248,.5)', [Math.max(1, Math.round((x1 - x0) / 2)), Math.max(1, Math.round((z1 - z0) / 2))]);
    const me = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), new THREE.MeshStandardMaterial({ map: t, roughness: 0.35, metalness: 0.25 }));
    me.rotation.x = -Math.PI / 2; me.position.set((x0 + x1) / 2, y + 0.006, (z0 + z1) / 2); me.receiveShadow = true; cena.add(me);
  };
  function telaMonitor(cor, icone) {
    return canvasTex(256, 160, (g, w, h) => {
      g.fillStyle = '#06101f'; g.fillRect(0, 0, w, h); g.fillStyle = cor; g.fillRect(0, 0, w, 16); g.globalAlpha = 0.55;
      for (let i = 0; i < 6; i++) g.fillRect(14, 30 + i * 18, 40 + ((i * 53) % 150), 6);
      g.globalAlpha = 1; g.font = '54px sans-serif'; g.textAlign = 'center'; g.fillText(icone || '•', w - 56, h / 2 + 18);
    });
  }
  function placa(texto, cor) {
    return canvasTex(768, 128, (g, w, h) => {
      g.fillStyle = 'rgba(8,12,24,.9)'; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 24); g.fill();
      g.strokeStyle = cor; g.lineWidth = 5; g.stroke();
      g.fillStyle = '#ffffff'; g.textAlign = 'center'; g.textBaseline = 'middle';
      let tam = 54; g.font = `700 ${tam}px Inter, system-ui, sans-serif`;
      while (g.measureText(texto.toUpperCase()).width > w - 70 && tam > 24) { tam -= 2; g.font = `700 ${tam}px Inter, system-ui, sans-serif`; } // cabe sempre na placa
      g.fillText(texto.toUpperCase(), w / 2, h / 2 + 3);
    });
  }
  const letreiro = (texto, cor, w, h, x, y, z) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: placa(texto, cor), transparent: true, toneMapped: false, side: THREE.DoubleSide }));
    m.position.set(x, y, z); cena.add(m); return m;
  };
  function posto(L, x, z, cor, icone, larg = 1.5, y = 0) { // agente senta em (x,z) olhando +z; mesa 0,8 m à frente
    const corC = new THREE.Color(cor);
    const mesa = grupo(x, z + 0.8, 0, y);
    caixaR(larg, 0.05, 0.78, CINZA, 0, 0.72, 0, mesa, 0.02);
    caixa(larg - 0.04, 0.02, 0.02, neonMat(cor), 0, 0.745, 0.38, mesa, false);
    for (const lx of [-1, 1]) caixa(0.05, 0.72, 0.62, PRETO, lx * (larg / 2 - 0.08), 0, 0, mesa);
    caixa(0.05, 0.22, 0.05, METAL, 0, 0.77, 0.05, mesa);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(0.86, 0.54), new THREE.MeshBasicMaterial({ map: telaMonitor(cor, icone), toneMapped: false }));
    tela.rotation.y = Math.PI; tela.position.set(0, 1.17, 0.02); mesa.add(tela);
    caixa(0.92, 0.6, 0.03, PRETO, 0, 0.87, 0.045, mesa);
    caixa(0.5, 0.012, 0.16, mat('#0b1020', 0.6), 0, 0.77, -0.2, mesa);
    const cad = grupo(x, z, 0, y);
    cil(0.05, 0.28, 0.06, PRETO, 0, 0.02, 0, cad, 5);
    cil(0.03, 0.03, 0.38, METAL, 0, 0.08, 0, cad, 8);
    caixaR(0.5, 0.07, 0.48, mat(corC.clone().multiplyScalar(0.55), 0.55), 0, 0.46, 0, cad, 0.03);
    caixaR(0.48, 0.52, 0.07, mat(corC.clone().multiplyScalar(0.55), 0.55), 0, 0.54, -0.25, cad, 0.03);
    colisor(L, x, z + 0.8, larg, 0.8);
  }
  function planta(L, x, z, s = 1, y = 0) {
    const g = grupo(x, z, 0, y);
    cil(0.2 * s, 0.16 * s, 0.34 * s, PRETO, 0, 0, 0, g, 16);
    cil(0.205 * s, 0.205 * s, 0.025, neonMat('#22d3ee'), 0, 0.3 * s, 0, g, 16);
    for (let i = 0; i < 4; i++) {
      const f = new THREE.Mesh(new THREE.ConeGeometry(0.12 * s, 0.75 * s, 5), mat(i % 2 ? '#1f9d6a' : '#2dd4bf', 0.7));
      f.position.set(Math.cos(i * 1.6) * 0.1 * s, 0.7 * s, Math.sin(i * 1.6) * 0.1 * s);
      f.rotation.set(Math.sin(i * 2.1) * 0.35, 0, Math.cos(i * 1.3) * 0.35); f.castShadow = true; g.add(f);
    }
    colisor(L, x, z, 0.5 * s, 0.5 * s);
  }
  function orbe(L, x, z, cor, y = 0) {
    const g = grupo(x, z, 0, y);
    cil(0.14, 0.2, 0.7, PRETO, 0, 0, 0, g, 16);
    const o = new THREE.Mesh(new THREE.IcosahedronGeometry(0.17, 1), new THREE.MeshStandardMaterial({ color: cor, emissive: cor, emissiveIntensity: 1.2, wireframe: true }));
    neon.push(o.material); o.position.y = 0.98; g.add(o);
    animados.push((t) => { o.rotation.y = t * 0.8; o.position.y = 0.98 + Math.sin(t * 1.6) * 0.03; });
    colisor(L, x, z, 0.4, 0.4);
  }
  function sofa(L, x, z, rot, cor, larg = 2.2, y = 0) {
    const g = grupo(x, z, rot, y);
    caixaR(larg, 0.34, 0.8, mat('#2b3550', 0.7), 0, 0.1, 0, g, 0.08);
    caixaR(larg, 0.5, 0.2, mat('#2b3550', 0.7), 0, 0.44, -0.34, g, 0.08);
    for (const lx of [-1, 1]) caixaR(0.16, 0.46, 0.8, mat('#2b3550', 0.7), lx * (larg / 2 - 0.08), 0.1, 0, g, 0.05);
    caixa(larg - 0.3, 0.025, 0.04, neonMat(cor), 0, 0.12, 0.4, g, false);
    const lateral = Math.abs(Math.cos(rot)) < 0.5;
    colisor(L, x, z, lateral ? 0.9 : larg, lateral ? larg : 0.9);
  }
  function estante(L, x, z, rot, larg, cor, y = 0) {
    const g = grupo(x, z, rot, y);
    caixa(larg, 2.0, 0.34, mat('#1d2740', 0.6, 0.3), 0, 0, 0, g);
    for (let r = 0; r < 4; r++) {
      caixa(larg - 0.06, 0.03, 0.3, METAL, 0, 0.45 + r * 0.42, 0.02, g, false);
      let px = -larg / 2 + 0.2;
      for (let i = 0; px < larg / 2 - 0.15; i++) {
        const w = 0.07 + ((i * 7 + r * 3) % 5) * 0.025, h = 0.22 + ((i * 11 + r) % 4) * 0.05;
        caixa(w, h, 0.2, mat(['#38bdf8', '#a78bfa', '#f472b6', '#fbbf24', '#34d399'][(i + r) % 5], 0.6), px + w / 2, 0.48 + r * 0.42, 0.04, g, false);
        px += w + 0.02;
      }
    }
    caixa(larg, 0.04, 0.04, neonMat(cor), 0, 1.98, 0.18, g, false);
    const lateral = Math.abs(Math.cos(rot)) < 0.5;
    colisor(L, x, z, lateral ? 0.4 : larg, lateral ? larg : 0.4);
  }

  // ---------- salas por nível ----------
  const salas = {};
  const niveis = [];
  const nivelDoAgente = (i) => (i === 0 ? TOPO : n - i); // gerente no topo; os outros descendo a partir do andar abaixo
  const terreo = { nivel: 0, y: 0, x0: XL, x1: XP, z0: ZB, z1: ZF, nome: 'Térreo — Recepção', pois: [] };
  niveis[0] = terreo;
  equipe.forEach((ag, i) => {
    const L = nivelDoAgente(i), y = L * H, top = i === 0;
    const zc = zPouso(L);
    const s = top
      ? { nivel: L, y, x0: CX0, x1: XP, z0: CZ0, z1: CZ1, gerente: true, assento: { x: -7.2, y, z: -1.4, rot: 0 }, lado: { x: -5.8, z: -1.4 } }
      : { nivel: L, y, x0: XL, x1: XP, z0: ZB, z1: ZF, assento: { x: -1.0, y, z: -2.5, rot: 0 }, lado: { x: 0.4, z: -2.5 } };
    s.porta = { dentro: { x: 3.5, z: zc }, fora: { x: 4.75, z: zc } };
    s.pois = []; s.cor = ag.cor;
    salas[ag.slug] = s; niveis[L] = s;
    SALAS[ag.slug] = { nome: `${top ? 'Cobertura' : `Andar ${L}`} — ${ag.nome}`, x0: s.x0, x1: s.x1, z0: s.z0, z1: s.z1, y, nivel: L };
  });
  terreo.porta = { dentro: { x: 3.5, z: zPouso(0) }, fora: { x: 4.75, z: zPouso(0) } };
  SALAS.terreo = { nome: 'Térreo — Recepção', x0: XL, x1: XP, z0: ZB, z1: ZF, y: 0, nivel: 0 };

  // lajes (com furo da escada)
  const furoZ = (L) => ((L - 1) % 2 === 0 ? [-2.9, 2.6] : [-2.6, 2.9]); // faixa de z em que o lance que chega ao nível L passa pelo furo
  const sobreLaje = (L, x, z) => {
    if (L === 0) return true;
    const top = L === TOPO;
    const x0 = top ? CX0 : XL, x1 = top ? CX1 : XE, z0 = top ? CZ0 : ZB, z1 = top ? CZ1 : ZF;
    if (x < x0 || x > x1 || z < z0 || z > z1) return false;
    const f = FAIXA[(L - 1) % 2], [za, zb] = furoZ(L);
    return !(x > f.x0 && x < f.x1 && z > za && z < zb);
  };
  for (let L = 1; L <= TOPO; L++) {
    const top = L === TOPO, y = L * H, f = FAIXA[(L - 1) % 2], [za, zb] = furoZ(L), outra = FAIXA[L % 2];
    const cor = niveis[L].cor || '#38bdf8';
    const x0 = top ? CX0 : XL, x1 = top ? CX1 : XE, z0 = top ? CZ0 : ZB, z1 = top ? CZ1 : ZF;
    laje(x0, XP, z0, z1, y, cor);                                     // lado da sala
    laje(f.x0, f.x1, z0, za, y); laje(f.x0, f.x1, zb, z1, y, cor);    // pista do furo: só as pontas
    laje(outra.x0, outra.x1, z0, z1, y, cor);                         // a outra pista, inteira
    if (top) laje(XE, x1, z0, z1, y, cor);
  }
  caixa(XE - XL + 1.2, 0.3, ZF - ZB + 1.2, LAJE, (XL + XE) / 2, -0.3, 0, cena, false); // base do prédio

  equipe.forEach((ag, i) => {
    const s = salas[ag.slug], L = s.nivel, y = s.y, top = i === 0, cor = ag.cor;
    const z = zPouso(L);
    if (top) {
      // ===== cobertura (maior e mais alta) =====
      const alt = ALT_COB;
      pisoTinto(CX0, CX1, CZ0, CZ1, y, cor);
      parede(CX0, CZ0, CX1, CZ0, { y, nivel: L, alt, normal: new THREE.Vector2(0, -1), cor });
      parede(CX0, CZ0, CX0, CZ1, { y, nivel: L, alt, normal: new THREE.Vector2(-1, 0), cor });
      parede(CX1, CZ0, CX1, CZ1, { y, nivel: L, alt, vid: true, cor });
      parede(CX0, CZ1, CX1, CZ1, { y, nivel: L, alt, vid: true, cor });
      caixa(CX1 - CX0 + 0.6, 0.3, CZ1 - CZ0 + 0.6, LAJE, 0, y + alt, 0, cena, false); // teto
      caixa(CX1 - CX0 + 0.6, 0.06, 0.08, neonMat('#f59e0b'), 0, y + alt + 0.1, CZ1 + 0.3, cena, false);
      letreiro('Agência IA Dream', '#f59e0b', 9, 1.2, 0, y + alt + 1.4, CZ1 - 0.2);
      for (const lx of [-4.2, 4.2]) cil(0.05, 0.05, 1.2, neonMat('#f59e0b'), lx, y + alt + 0.3, CZ1 - 0.2, cena, 8);
      posto(L, s.assento.x, s.assento.z, cor, ag.icone, 2.2, y);
      for (const lx of [-1.05, 1.05]) {
        const m = new THREE.Mesh(new THREE.PlaneGeometry(0.6, 0.38), new THREE.MeshBasicMaterial({ map: telaMonitor(cor, '📊'), toneMapped: false }));
        m.rotation.y = Math.PI + lx * -0.35; m.position.set(s.assento.x + lx, y + 1.12, s.assento.z + 0.85); cena.add(m);
      }
      sofa(L, -3.2, -2.3, Math.PI, '#a78bfa', 2.6, y); // sofá de costas para a frente, olhando a TV na parede do fundo
      caixaR(1.0, 0.34, 1.3, CINZA, -3.2, y, -3.7, cena, 0.04);
      estante(L, -8.6, 2.2, Math.PI / 2, 3.0, cor, y);
      planta(L, -8.3, 4.8, 1.3, y); planta(L, 8.5, -4.9, 1.3, y); planta(L, -8.3, -4.9, 1.3, y);
      orbe(L, 7.6, 3.4, cor, y);
      { const g = grupo(8.2, -1.2, 0, y); caixaR(0.7, 1.0, 3.2, CINZA, 0, 0, 0, g, 0.05); caixa(0.74, 0.04, 3.24, neonMat('#f59e0b'), 0, 1.0, 0, g, false); colisor(L, 8.2, -1.2, 0.8, 3.3); }
      s.tv = { x: -3.2 };
      s.pois.push({ x: -3.2, y, z: -0.4, rot: Math.PI, nivel: L }, { x: 0.5, y, z: 4.6, rot: 0, nivel: L, nome: 'janela' }, { x: 7.2, y, z: -1.2, rot: Math.PI / 2, nivel: L, nome: 'bar' });
      return;
    }
    // ===== andar comum =====
    pisoTinto(XL, XE, ZB, ZF, y, cor);
    parede(XL, ZB, XE, ZB, { y, nivel: L, normal: new THREE.Vector2(0, -1), cor });
    parede(XL, ZB, XL, ZF, { y, nivel: L, normal: new THREE.Vector2(-1, 0), cor });
    parede(XE, ZB, XE, ZF, { y, nivel: L, vid: true, cor });
    parede(XL, ZF, XE, ZF, { y, nivel: L, vid: true, cor });
    parede(XP, ZB, XP, z - 0.55, { y, nivel: L, vid: true, cor }); // partição da escada, com porta no lado do pouso
    parede(XP, z + 0.55, XP, ZF, { y, nivel: L, vid: true, cor });
    posto(L, s.assento.x, s.assento.z, cor, ag.icone, 1.5, y);
    estante(L, -4.3, ZB + 0.3, 0, 2.6, cor, y);
    sofa(L, -3.6, 1.7, 0, cor, 2.0, y);
    caixaR(0.9, 0.34, 0.6, CINZA, -3.6, y, 2.7, cena, 0.04); colisor(L, -3.6, 2.7, 0.9, 0.6);
    planta(L, -5.5, 3.3, 1.1, y); planta(L, 3.3, -3.4, 1.0, y);
    orbe(L, 2.7, -2.4, cor, y);
    letreiro(`${L}º · ${ag.nome}`, cor, 3.1, 0.52, -0.9, y + H - 0.62, ZF - 0.12);
    s.pois.push({ x: 1.2, y, z: 3.1, rot: 0, nivel: L, nome: 'janela' }, { x: -3.6, y, z: 1.55, rot: 0, nivel: L, sentar: true },
      { x: -4.3, y, z: -2.2, rot: Math.PI, nivel: L, nome: 'estante' }, { x: 2.2, y, z: -1.4, rot: Math.PI / 2, nivel: L, nome: 'orbe' });
  });

  // ---------- térreo / recepção ----------
  { const y = 0;
    pisoTinto(XL, XE, ZB, ZF, y, '#38bdf8');
    parede(XL, ZB, XE, ZB, { y, nivel: 0, normal: new THREE.Vector2(0, -1) });
    parede(XL, ZB, XL, ZF, { y, nivel: 0, normal: new THREE.Vector2(-1, 0) });
    parede(XE, ZB, XE, ZF, { y, nivel: 0, vid: true });
    parede(XL, ZF, -1.3, ZF, { y, nivel: 0, vid: true }); parede(1.3, ZF, XE, ZF, { y, nivel: 0, vid: true }); // fachada com entrada no centro
    const zg = zPouso(0);
    parede(XP, ZB, XP, zg - 0.55, { y, nivel: 0, vid: true }); parede(XP, zg + 0.55, XP, ZF, { y, nivel: 0, vid: true });
    { const g = grupo(-1.2, 0.2); // mesa holográfica
      cil(0.9, 1.0, 0.46, PRETO, 0, 0, 0, g, 40); cil(0.85, 0.85, 0.03, neonMat('#22d3ee'), 0, 0.46, 0, g, 40);
      const anel = new THREE.Mesh(new THREE.TorusGeometry(1.12, 0.02, 8, 72), neonMat('#22d3ee')); anel.rotation.x = Math.PI / 2; anel.position.y = 0.04; g.add(anel);
      const ico = new THREE.Mesh(new THREE.IcosahedronGeometry(0.48, 1), new THREE.MeshStandardMaterial({ color: '#67e8f9', emissive: '#22d3ee', emissiveIntensity: 1.4, wireframe: true })); neon.push(ico.material); g.add(ico);
      const r1 = new THREE.Mesh(new THREE.TorusGeometry(0.7, 0.012, 6, 60), neonMat('#a78bfa')); g.add(r1);
      const r2 = new THREE.Mesh(new THREE.TorusGeometry(0.6, 0.012, 6, 60), neonMat('#f472b6')); g.add(r2);
      animados.push((t) => { ico.rotation.y = t * 0.7; ico.rotation.x = t * 0.35; r1.rotation.x = t * 0.9; r2.rotation.y = t * 1.1; r2.rotation.x = 1.2; ico.position.y = r1.position.y = r2.position.y = 1.35 + Math.sin(t * 1.3) * 0.05; });
      colisor(0, -1.2, 0.2, 2.0, 2.0); }
    sofa(0, -4.2, 0.2, Math.PI / 2, '#22d3ee', 2.4); sofa(0, 1.9, 0.2, -Math.PI / 2, '#f472b6', 2.4);
    { const g = grupo(0.6, -3.5); caixaR(2.8, 1.0, 0.6, CINZA, 0, 0, 0, g, 0.05); caixa(2.84, 0.04, 0.64, neonMat('#f59e0b'), 0, 1.0, 0, g, false); colisor(0, 0.6, -3.5, 2.9, 0.7); }
    { const g = grupo(-4.9, -3.4); caixa(0.9, 1.9, 0.6, PRETO, 0, 0, 0, g);
      for (let i = 0; i < 9; i++) caixa(0.7, 0.04, 0.02, neonMat(i % 3 === 0 ? '#22c55e' : '#38bdf8'), 0, 0.2 + i * 0.19, 0.31, g, false);
      colisor(0, -4.9, -3.4, 0.9, 0.6); }
    planta(0, -5.5, 3.3, 1.2); planta(0, 3.4, 3.3, 1.2); planta(0, 3.4, -3.3, 1.1);
    letreiro('Térreo · Recepção', '#38bdf8', 3.1, 0.52, -0.9, H - 0.62, ZF - 0.12);
    terreo.pois.push({ x: -2.8, y: 0, z: -0.8, rot: Math.PI / 2, nivel: 0 }, { x: 0.5, y: 0, z: 1.2, rot: Math.PI, nivel: 0 },
      { x: 0.6, y: 0, z: -2.7, rot: Math.PI, nivel: 0, nome: 'café' }, { x: -1.2, y: 0, z: 2.9, rot: 0, nivel: 0, nome: 'janela' },
      { x: -4.2, y: 0, z: -0.45, rot: Math.PI / 2, nivel: 0, sentar: true }, { x: -4.2, y: 0, z: 0.85, rot: Math.PI / 2, nivel: 0, sentar: true },
      { x: 1.9, y: 0, z: -0.3, rot: -Math.PI / 2, nivel: 0, sentar: true }, { x: 1.9, y: 0, z: 0.9, rot: -Math.PI / 2, nivel: 0, sentar: true }); }

  // ---------- escadas em U ----------
  const degrauMat = mat('#2b3550', 0.5, 0.4);
  for (let j = 0; j < TOPO; j++) {
    const f = FAIXA[j % 2], zIni = j % 2 === 0 ? -ZV : ZV, zFim = -zIni, y0 = j * H, passos = 16;
    const comp = Math.hypot(2 * ZV, H), ang = Math.atan2(H, 2 * ZV), sinal = zFim > zIni ? -1 : 1;
    for (let i = 0; i < passos; i++) {
      const t = (i + 0.5) / passos;
      caixa(0.8, 0.07, (2 * ZV) / passos + 0.03, degrauMat, f.xc, y0 + H * t - 0.07, zIni + (zFim - zIni) * t, cena, false);
    }
    const base = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.1, comp), PRETO);
    base.position.set(f.xc, y0 + H / 2 - 0.2, (zIni + zFim) / 2); base.rotation.x = sinal * ang; cena.add(base);
    for (const dx of [-0.41, 0.41]) {
      const e = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.04, comp), neonMat('#38bdf8'));
      e.position.set(f.xc + dx, y0 + H / 2 + 0.03, (zIni + zFim) / 2); e.rotation.x = sinal * ang; cena.add(e);
    }
  }
  for (let L = 0; L < TOPO; L++) caixa(0.05, 0.05, 2 * ZV, neonMat('#22d3ee'), XE - 0.06, L * H + 1.0, 0, cena, false);

  // ---------- TV de 100" do Segundo Cérebro (parede do fundo da cobertura, virada para a frente) ----------
  const topoSala = niveis[TOPO];
  const telaCerebro = (() => {
    const canvas = document.createElement('canvas'); canvas.width = 1280; canvas.height = 720;
    const textura = new THREE.CanvasTexture(canvas); textura.colorSpace = THREE.SRGBColorSpace; textura.anisotropy = 8;
    const W = 2.21, Hh = 1.245, yy = topoSala.y + 1.55;
    const g = grupo(topoSala.tv.x, CZ0 + 0.12, 0);
    caixa(W + 0.1, Hh + 0.1, 0.07, PRETO, 0, yy - (Hh + 0.1) / 2, 0.04, g, false);
    const tela = new THREE.Mesh(new THREE.PlaneGeometry(W, Hh), new THREE.MeshBasicMaterial({ map: textura, toneMapped: false }));
    tela.position.set(0, yy, 0.085); g.add(tela);
    caixa(W + 0.12, 0.03, 0.09, neonMat('#a78bfa'), 0, yy + Hh / 2 + 0.05, 0.04, g, false);
    caixa(1.8, 0.05, 0.34, PRETO, 0, topoSala.y + 0.42, 0.22, g); caixa(1.8, 0.04, 0.34, CINZA, 0, topoSala.y + 0.76, 0.22, g);
    return { canvas, textura };
  })();

  // ---------- luzes ----------
  const altTotal = TOPO * H + ALT_COB + 2.5;
  const hemi = new THREE.HemisphereLight(0xdbe9ff, 0x3a4468, 1.9); cena.add(hemi);
  const sol = new THREE.DirectionalLight(0xffffff, 1.6);
  sol.position.set(28, altTotal + 8, 50); sol.target.position.set(0, altTotal / 2, 0); cena.add(sol.target);
  sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048);
  Object.assign(sol.shadow.camera, { left: -18, right: 18, top: altTotal / 2 + 6, bottom: -altTotal / 2 - 6, near: 5, far: 220 });
  sol.shadow.bias = -0.0005; cena.add(sol);

  function definirNoite(noite) {
    cena.background.copy(noite ? ceuNoite : ceuDia);
    cena.fog.color.copy(noite ? ceuNoite : ceuDia);
    hemi.intensity = noite ? 0.75 : 1.9;
    sol.intensity = noite ? 0.2 : 1.6;
    sol.color.set(noite ? 0x8fa6ff : 0xffffff);
    chaoFora.material.color.set(noite ? '#0c1322' : '#9db0c6');
    for (const m of neon) m.emissiveIntensity = noite ? 2.6 : 1.5;
    vidro.opacity = noite ? 0.1 : 0.14;
  }
  definirNoite(false);

  function atualizar(camera, dt, t) {
    const k = Math.min(1, dt * 7);
    for (const p of paredes) { // paredes do fundo/lado abaixam quando a câmera está atrás delas
      const fora = (camera.position.x - p.cx) * p.normal.x + (camera.position.z - p.cz) * p.normal.y > 0.3;
      p.escala += ((fora ? 0.14 : 1) - p.escala) * k;
      p.g.scale.y = p.escala;
    }
    for (const f of animados) f(t);
  }

  // ---------- altura do chão (andar, escada) e colisores por nível ----------
  function alturaDoChao(x, z, y) {
    const cand = [];
    const L0 = Math.round(y / H);
    for (let L = Math.max(0, L0 - 1); L <= Math.min(TOPO, L0 + 1); L++) if (sobreLaje(L, x, z)) cand.push(L * H);
    for (let j = Math.max(0, L0 - 1); j <= Math.min(TOPO - 1, L0); j++) {
      const f = FAIXA[j % 2];
      if (x < f.x0 || x > f.x1) continue;
      const zIni = j % 2 === 0 ? -ZV : ZV, zFim = -zIni, t = (z - zIni) / (zFim - zIni);
      if (t >= 0 && t <= 1) cand.push(j * H + t * H);
    }
    let melhor = null;
    for (const c of cand) if (melhor === null || Math.abs(c - y) < Math.abs(melhor - y)) melhor = c;
    return melhor !== null && Math.abs(melhor - y) <= 0.7 ? melhor : null;
  }
  const colisoresDe = (y) => colisoresPorNivel[Math.max(0, Math.min(TOPO, Math.round(y / H)))];

  // rota entre níveis: de "fora" da porta do nível A até "fora" da porta do nível B, pelos lances da escada
  function rotaEntreNiveis(A, B) {
    const pts = [];
    if (A === B) return pts;
    const subir = B > A;
    for (let L = A; L !== B; L += subir ? 1 : -1) {
      const j = subir ? L : L - 1; // lance usado
      const f = FAIXA[j % 2], zIni = j % 2 === 0 ? -ZV : ZV, zFim = -zIni, yIni = j * H, yFim = (j + 1) * H;
      if (subir) pts.push({ x: f.xc, y: yIni, z: zIni }, { x: f.xc, y: yFim, z: zFim });
      else pts.push({ x: f.xc, y: yFim, z: zFim }, { x: f.xc, y: yIni, z: zIni });
    }
    return pts;
  }

  return { cena, salas, niveis, terreo, TOPO, atualizar, definirNoite, telaCerebro, alturaDoChao, colisoresDe, rotaEntreNiveis,
    limites: { x0: CX0, x1: CX1, z0: CZ0, z1: CZ1 }, altura: altTotal, nivelH: H, centro: new THREE.Vector3(0, altTotal / 2, 0) };
}
