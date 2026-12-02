// Escritório da Agência — PLANTA "SALAS GAMER" (19/11/2026).
// Uma fileira de 8 salinhas (uma por agente visível) no estilo do quarto isométrico gamer de referência
// (escritorio/referencias/sala-gamer-isometrica.webp): caixa aberta com 2 paredes + chão, parede de ripas de madeira,
// mesa de canto com monitor, cadeira ergonômica, gaveteiro, prateleiras com plantas, quadros, relógio, janela, tapete, luz quente.
// Cada sala tem a sua paleta (madeira / parede / luz) e um conjunto de objetos da função do agente.
// Atrás da fileira fica a SALA DO GERENTE (maior, mais premium) com a TV grande do Segundo Cérebro.
// Mesma API de mundo.js: criarMundo(equipe) → { cena, colisores, salas, pois, zonas, rota, atualizar, definirNoite, telaCerebro, limites, centro, ... }
// x → leste, z → sul (câmera). A planta antiga (Fase 1) continua em mundo.js (?planta=antiga).
// Como trocar cores / reativar agentes: escritorio/LEIA-ME-SALAS-GAMER.md.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { mat, carregarKit, KIT } from './mundo.js';

export const SALAS = {};

// ---------- PALETAS (uma por sala; edite aqui para trocar as cores) ----------
// parede = cor da parede escura · madeira = ripas, mesa e piso · luz = LED, janela e luz da sala · tapete = cor do tapete felpudo
export const PALETAS = {
  'especialista-instagram': { nome: 'rosa',        parede: '#2c2231', madeira: '#c4607e', luz: '#ff5fa2', tapete: '#c9bcc2' },
  'social-media':           { nome: 'ciano',       parede: '#1d2b33', madeira: '#4da9b5', luz: '#35e0ff', tapete: '#bccdd0' },
  'especialista-ganchos':   { nome: 'laranja-âmbar', parede: '#2a2a27', madeira: '#c9783c', luz: '#ffa040', tapete: '#d0c8be' },
  'especialista-frases':    { nome: 'dourado',     parede: '#2d2a23', madeira: '#c9a24a', luz: '#ffd66b', tapete: '#d2ccb8' },
  'web-designer':           { nome: 'roxo',        parede: '#261f34', madeira: '#7f5cc2', luz: '#a883ff', tapete: '#c8c2d6' },
  'editor-de-video':        { nome: 'azul-neon',   parede: '#1b2234', madeira: '#4b78cc', luz: '#4aa8ff', tapete: '#bcc6d8' },
  'editor-de-palestras':    { nome: 'vermelho',    parede: '#2e1f21', madeira: '#a8362f', luz: '#ff4a4a', tapete: '#d6c0c2' },
  'editor-viral-podcast':   { nome: 'verde',       parede: '#1f2b25', madeira: '#5b9b5e', luz: '#5aff9a', tapete: '#bdd2c3' },
};
const PALETA_GERENTE = { nome: 'ouro e nogueira', parede: '#241d1a', madeira: '#7a4a2a', luz: '#ffb867', tapete: '#2d2a2c' };
// ordem da fileira (esquerda → direita) e o que cada sala tem de especial
const ORDEM_FILEIRA = ['especialista-instagram', 'social-media', 'especialista-ganchos', 'especialista-frases', 'web-designer', 'editor-de-video', 'editor-de-palestras', 'editor-viral-podcast'];
const GER = 'gerente-geral';

// ---------- medidas ----------
const SW = 4.6, SD = 4.4, GAPZ = 1.3, PZ = SD + GAPZ;          // sala: largura, profundidade, espaço entre salas empilhadas
const CORR = 1.8, COL_X = CORR + SW / 2;                      // meia largura do corredor e distância do centro das salas ao eixo do corredor
const GW = 12.8, GD = 7.2, GX = 0, GZ = -(SD / 2 + 1.6 + GD / 2); // sala do gerente: no fundo (norte), ao final do corredor
const HP = 2.5;                                               // altura das paredes das salinhas

// ---------- texturas ----------
let semente = 11; const alea = () => { semente = (semente * 16807) % 2147483647; return (semente - 1) / 2147483646; };
function canvasTex(w, h, desenhar, repetir) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  desenhar(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  if (repetir) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repetir); }
  return t;
}
const rep = (tex, rx, rz) => { const t = tex.clone(); t.needsUpdate = true; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rx, rz); return t; };
function texGrao() { // veio de madeira em tons de cinza (a cor vem do material)
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#d6d6d6'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) { const y = alea() * h; g.strokeStyle = `rgba(60,60,60,${0.05 + alea() * 0.12})`; g.lineWidth = 0.6 + alea() * 2.2; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x * 0.05 + i) * 3); g.stroke(); }
    for (let k = 0; k < 4; k++) { g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(0, k * 64, w, 1.5); }
  });
}
function texPiso() { // tábuas escuras (cor vem do material)
  return canvasTex(256, 256, (g, w, h) => {
    for (let i = 0; i < 8; i++) { const v = 0.78 + ((i * 53) % 9) / 38; g.fillStyle = `rgb(${190 * v | 0},${190 * v | 0},${190 * v | 0})`; g.fillRect(0, i * 32, w, 32); g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(0, i * 32, w, 2); g.fillRect((i * 97) % 220 + 14, i * 32, 2, 32);
      for (let k = 0; k < 8; k++) { g.fillStyle = 'rgba(0,0,0,.06)'; g.fillRect(0, i * 32 + 4 + k * 3.4, w, 1); } }
  });
}
function texFelpudo() { // tapete felpudo mesclado (cinza/branco), como o da referência
  return canvasTex(256, 256, (g, w, h) => {
    g.fillStyle = '#b8b4ae'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 70; i++) { const x = alea() * w, y = alea() * h, r = 14 + alea() * 40; const gr = g.createRadialGradient(x, y, 0, x, y, r); const c = alea() > 0.5 ? '255,255,255' : '70,66,62'; gr.addColorStop(0, `rgba(${c},${0.12 + alea() * 0.22})`); gr.addColorStop(1, `rgba(${c},0)`); g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2); }
    for (let i = 0; i < 3500; i++) { const v = alea(); g.fillStyle = v > 0.5 ? `rgba(255,255,255,${(v - 0.5) * 0.3})` : `rgba(0,0,0,${(0.5 - v) * 0.35})`; g.fillRect(alea() * w, alea() * h, 2, 2); }
  });
}
function texGlow() {
  return canvasTex(128, 128, (g, w, h) => { const r = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(0.45, 'rgba(255,255,255,.4)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h); });
}
function texJanela(cor) { // luz de fora (gradiente claro)
  return canvasTex(128, 192, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#fffdf6'); gr.addColorStop(0.6, '#fff1d6'); gr.addColorStop(1, cor); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
}
function texTexto(txt, sub, cor, fundo = '#14121a', w = 1024, h = 256) {
  return canvasTex(w, h, (g) => {
    g.fillStyle = fundo; g.fillRect(0, 0, w, h); g.strokeStyle = cor; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = '#fff'; g.font = '800 96px Inter, system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, w / 2, sub ? h / 2 - 22 : h / 2);
    if (sub) { g.fillStyle = cor; g.font = '600 38px Inter, system-ui, sans-serif'; g.fillText(sub, w / 2, h - 60); }
  });
}
function texPoster(tipo, cor) { // quadros de parede (abstratos, sem números nem marcas)
  return canvasTex(200, 280, (g, w, h) => {
    g.fillStyle = '#16141a'; g.fillRect(0, 0, w, h);
    g.fillStyle = cor;
    if (tipo === 'tipo') { g.font = '900 54px Helvetica, Arial, sans-serif'; g.textAlign = 'left'; g.fillStyle = '#f3efe6'; g.fillText('Helve', 16, 110); g.fillStyle = cor; g.fillText('tica', 16, 168); g.fillRect(16, 200, 90, 6); }
    else if (tipo === 'sol') { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#222'); gr.addColorStop(0.55, cor); gr.addColorStop(1, '#201218'); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = '#ffe9c0'; g.beginPath(); g.arc(100, 130, 44, 0, 7); g.fill(); g.fillStyle = '#16141a'; g.beginPath(); g.moveTo(0, 190); g.lineTo(60, 150); g.lineTo(110, 190); g.lineTo(160, 160); g.lineTo(200, 190); g.lineTo(200, 280); g.lineTo(0, 280); g.fill(); }
    else if (tipo === 'ux') { g.fillStyle = '#e9e5dc'; g.font = '900 96px Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.fillText('UX', 100, 150); g.fillStyle = cor; g.fillRect(40, 190, 120, 8); g.fillRect(40, 210, 70, 8); }
    else if (tipo === 'rec') { g.beginPath(); g.arc(100, 100, 34, 0, 7); g.fill(); g.fillStyle = '#e9e5dc'; g.font = '800 34px Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.fillText('REC', 100, 200); }
    else if (tipo === 'aspas') { g.fillStyle = cor; g.font = '900 170px Georgia, serif'; g.textAlign = 'center'; g.fillText('“', 100, 170); g.fillStyle = '#e9e5dc'; for (let i = 0; i < 3; i++) g.fillRect(36, 190 + i * 18, 128 - i * 26, 7); }
    else if (tipo === 'gancho') { g.strokeStyle = cor; g.lineWidth = 14; g.lineCap = 'round'; g.beginPath(); g.moveTo(100, 40); g.lineTo(100, 150); g.arc(80, 150, 20, 0, Math.PI); g.stroke(); g.fillStyle = '#e9e5dc'; g.font = '800 30px Helvetica, Arial, sans-serif'; g.textAlign = 'center'; g.fillText('GANCHO', 100, 235); }
    else if (tipo === 'cores') { for (let i = 0; i < 5; i++) { g.fillStyle = `hsl(${i * 62 + 10},70%,${50 + i * 3}%)`; g.beginPath(); g.arc(100, 140, 78 - i * 15, 0, 7); g.fill(); } }
    else if (tipo === 'onda') { g.strokeStyle = cor; g.lineWidth = 5; g.beginPath(); for (let x = 10; x < 190; x += 4) { const a = 10 + 70 * Math.abs(Math.sin(x * 0.09) * Math.cos(x * 0.031)); g.moveTo(x, 140 - a); g.lineTo(x, 140 + a); } g.stroke(); }
    else if (tipo === 'play') { g.beginPath(); g.moveTo(70, 90); g.lineTo(70, 190); g.lineTo(152, 140); g.closePath(); g.fill(); }
    else if (tipo === 'grade') { for (let i = 0; i < 9; i++) { g.fillStyle = i % 2 ? cor : '#3a3642'; g.fillRect(20 + (i % 3) * 56, 50 + Math.floor(i / 3) * 56, 50, 50); } }
    else { g.fillRect(30, 60, 140, 14); g.fillRect(30, 90, 90, 8); g.fillRect(30, 120, 140, 90); }
  });
}
// ---- telas de monitor (uma por função) ----
function texTela(tipo, cor, w = 512, h = 288, tt = 0) {
  return canvasTex(w, h, (g) => {
    g.fillStyle = '#0a0d16'; g.fillRect(0, 0, w, h);
    const barra = (x, y, ww, c = cor, a = 0.9) => { g.globalAlpha = a; g.fillStyle = c; g.fillRect(x, y, ww, 9); g.globalAlpha = 1; };
    if (tipo === 'paisagem') { // foto de paisagem (como o monitor da referência)
      const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#16314f'); gr.addColorStop(0.5, '#e07b3a'); gr.addColorStop(0.62, '#f2b872'); gr.addColorStop(1, '#101822'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = '#0c1218'; g.beginPath(); g.moveTo(0, h * 0.7); g.lineTo(w * 0.2, h * 0.5); g.lineTo(w * 0.38, h * 0.66); g.lineTo(w * 0.6, h * 0.45); g.lineTo(w * 0.85, h * 0.68); g.lineTo(w, h * 0.55); g.lineTo(w, h); g.lineTo(0, h); g.fill();
      g.fillStyle = '#1b6f9a'; g.fillRect(0, h * 0.82, w, h * 0.18);
    } else if (tipo === 'feed') { // grade do Instagram + perfil
      g.fillStyle = '#12101a'; g.fillRect(0, 0, w, h); g.fillStyle = cor; g.beginPath(); g.arc(46, 40, 24, 0, 7); g.fill(); barra(84, 28, 140, '#fff', 0.8); barra(84, 48, 90, cor, 0.7);
      for (let i = 0; i < 12; i++) { g.fillStyle = `hsl(${(i * 37 + 330) % 360},60%,${38 + (i % 3) * 8}%)`; g.fillRect(24 + (i % 4) * 118, 84 + Math.floor(i / 4) * 66, 110, 60); }
      g.fillStyle = cor; g.font = '28px sans-serif'; g.fillText('♥ 12k   💬 480', 300, 50);
    } else if (tipo === 'agenda') { // calendário de posts
      g.fillStyle = '#10161c'; g.fillRect(0, 0, w, h); g.fillStyle = cor; g.fillRect(0, 0, w, 30);
      for (let r = 0; r < 4; r++) for (let c = 0; c < 7; c++) { g.strokeStyle = 'rgba(255,255,255,.18)'; g.strokeRect(14 + c * 70, 46 + r * 56, 66, 52); if ((r * 7 + c) % 3 === 0) { g.fillStyle = `hsl(${(r * 50 + c * 30 + 160) % 360},70%,60%)`; g.fillRect(20 + c * 70, 58 + r * 56, 54, 12); g.fillStyle = 'rgba(255,255,255,.5)'; g.fillRect(20 + c * 70, 76 + r * 56, 36, 6); } }
    } else if (tipo === 'gancho') { // gancho em destaque
      g.fillStyle = '#17110c'; g.fillRect(0, 0, w, h); g.strokeStyle = cor; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(110, 40); g.lineTo(110, 160); g.arc(86, 160, 24, 0, Math.PI); g.stroke();
      g.fillStyle = '#fff'; g.font = '800 54px Inter, sans-serif'; g.textAlign = 'left'; g.fillText('GANCHO', 190, 120); barra(190, 140, 260); barra(190, 162, 180, '#fff', 0.5); barra(30, 230, 460, cor, 0.35);
    } else if (tipo === 'frase') { // cartão preto de frase
      g.fillStyle = '#050505'; g.fillRect(0, 0, w, h); g.fillStyle = cor; g.font = '900 120px Georgia, serif'; g.textAlign = 'left'; g.fillText('“', 30, 120);
      g.fillStyle = '#f1ede4'; for (let i = 0; i < 4; i++) g.fillRect(70, 100 + i * 34, 360 - ((i * 53) % 110), 12); g.fillStyle = cor; g.fillRect(70, 250, 70, 5);
    } else if (tipo === 'arte') { // mesa de arte: roda de cor + pranchas
      g.fillStyle = '#16121f'; g.fillRect(0, 0, w, h); for (let i = 0; i < 6; i++) { g.fillStyle = `hsl(${i * 60},72%,58%)`; g.beginPath(); g.moveTo(110, 140); g.arc(110, 140, 80, i * Math.PI / 3, (i + 1) * Math.PI / 3); g.fill(); }
      g.fillStyle = '#16121f'; g.beginPath(); g.arc(110, 140, 34, 0, 7); g.fill(); g.fillStyle = '#e9e5dc'; g.fillRect(230, 40, 240, 120); g.fillStyle = cor; g.beginPath(); g.arc(310, 100, 30, 0, 7); g.fill(); g.fillStyle = '#1f1a2e'; g.fillRect(350, 70, 90, 70); barra(230, 190, 240, cor, 0.7); barra(230, 214, 160, '#fff', 0.45);
    } else if (tipo === 'timeline') { // linha do tempo de edição
      g.fillStyle = '#10141f'; g.fillRect(0, 0, w, h); g.fillStyle = '#0a2a4a'; g.fillRect(24, 16, 220, 124); g.fillStyle = '#16314f'; g.fillRect(256, 16, 232, 124); g.fillStyle = cor; g.beginPath(); g.moveTo(110, 50); g.lineTo(110, 106); g.lineTo(160, 78); g.fill();
      const cl = ['#2e6fd8', '#7a4ac8', '#d98a2e', '#2eb88a']; for (let r = 0; r < 4; r++) { let x = 20 + ((r * 41) % 60); while (x < w - 40) { const l = 50 + ((x * 7 + r * 31) % 90); g.fillStyle = cl[r]; g.globalAlpha = 0.85; g.fillRect(x, 156 + r * 30, l, 24); g.globalAlpha = 1; x += l + 6; } }
      const px = 150 + ((tt * 60) % 260); g.fillStyle = '#ff3b3b'; g.fillRect(px, 146, 3, 130); g.beginPath(); g.moveTo(px - 7, 146); g.lineTo(px + 10, 146); g.lineTo(px + 1.5, 158); g.fill();
    } else if (tipo === 'palco') { // slides de palestra
      g.fillStyle = '#1a0f10'; g.fillRect(0, 0, w, h); g.fillStyle = cor; g.fillRect(30, 30, 300, 170); g.fillStyle = '#fff'; g.font = '800 40px Inter, sans-serif'; g.textAlign = 'left'; g.fillText('PALESTRA', 52, 96); barra(52, 118, 220, '#fff', 0.7); barra(52, 140, 150, '#fff', 0.5);
      for (let i = 0; i < 3; i++) { g.fillStyle = '#2a1618'; g.fillRect(350, 30 + i * 58, 130, 50); g.fillStyle = cor; g.fillRect(358, 38 + i * 58, 60, 7); } barra(30, 226, 450, cor, 0.35);
    } else if (tipo === 'onda') { // forma de onda de áudio (podcast)
      g.fillStyle = '#0c1511'; g.fillRect(0, 0, w, h); g.fillStyle = '#ff3b3b'; g.beginPath(); g.arc(30, 28, 9, 0, 7); g.fill(); g.fillStyle = '#fff'; g.font = '700 22px sans-serif'; g.fillText('REC  00:42:10', 50, 36);
      for (const yy of [110, 210]) { g.strokeStyle = cor; g.lineWidth = 4; g.beginPath(); for (let x = 20; x < w - 20; x += 6) { const a = 6 + 44 * Math.abs(Math.sin(x * 0.045 + yy + tt) * Math.cos(x * 0.013 + tt * 0.6)); g.moveTo(x, yy - a); g.lineTo(x, yy + a); } g.stroke(); }
    } else if (tipo === 'brain') { // painel genérico
      g.fillStyle = '#100d09'; g.fillRect(0, 0, w, h); barra(30, 40, 200); barra(30, 66, 320, '#fff', 0.5); barra(30, 92, 260, '#fff', 0.35); g.fillStyle = cor; for (let i = 0; i < 8; i++) g.fillRect(40 + i * 54, 250 - 30 - ((i * 47) % 100), 38, 30 + ((i * 47) % 100));
    }
  });
}
function texCalendario(cor) { // quadro de planejamento (parede)
  return canvasTex(320, 220, (g, w, h) => {
    g.fillStyle = '#f2eee6'; g.fillRect(0, 0, w, h); g.fillStyle = cor; g.fillRect(0, 0, w, 34);
    for (let r = 0; r < 4; r++) for (let c = 0; c < 7; c++) { g.strokeStyle = '#b8b2a6'; g.strokeRect(8 + c * 43, 44 + r * 41, 41, 39); if ((r * 7 + c) % 4 === 1) { g.fillStyle = cor; g.globalAlpha = 0.8; g.fillRect(12 + c * 43, 56 + r * 41, 33, 9); g.globalAlpha = 1; } }
  });
}
function texNeon(forma, cor) { // letreiro neon (fundo transparente)
  return canvasTex(256, 256, (g, w, h) => {
    g.clearRect(0, 0, w, h); g.lineCap = 'round'; g.lineJoin = 'round';
    const tra = (largura, c, blur) => { g.shadowColor = cor; g.shadowBlur = blur; g.strokeStyle = c; g.lineWidth = largura; g.beginPath();
      if (forma === 'coracao') { g.moveTo(128, 210); g.bezierCurveTo(30, 140, 40, 50, 100, 60); g.bezierCurveTo(118, 64, 126, 78, 128, 90); g.bezierCurveTo(130, 78, 138, 64, 156, 60); g.bezierCurveTo(216, 50, 226, 140, 128, 210); }
      else if (forma === 'gancho') { g.moveTo(150, 40); g.lineTo(150, 150); g.arc(110, 150, 40, 0, Math.PI); g.lineTo(70, 120); g.moveTo(138, 30); g.lineTo(162, 30); }
      else if (forma === 'ar') { g.arc(128, 128, 70, 0, 7); g.moveTo(128, 90); g.lineTo(128, 128); g.lineTo(156, 144); }
      else if (forma === 'aspas') { g.moveTo(60, 70); g.lineTo(100, 70); g.lineTo(100, 130); g.lineTo(70, 180); g.moveTo(140, 70); g.lineTo(180, 70); g.lineTo(180, 130); g.lineTo(150, 180); }
      else { g.moveTo(60, 190); g.lineTo(128, 50); g.lineTo(196, 190); g.closePath(); }
      g.stroke(); };
    tra(14, cor, 30); tra(7, '#ffffff', 8);
  });
}

// ---------- mundo ----------
export async function criarMundo(equipe, opcoes = {}) {
  // personagens das folhas (19/11/2026): a cadeira vira para a sala (o personagem sentado aparece de frente, com o notebook/tablet no colo)
  const ROT_CADEIRA = opcoes.cadeiraParaFora ? 0 : Math.PI;
  await carregarKit();
  const cena = new THREE.Scene();
  const neon = [], colisores = [], animados = [], pools = [], luzesPonto = [], paredes = [], telasVivas = [];
  const GLOW = texGlow(), GRAO = texGrao(), PISOTEX = texPiso(), FELPUDO = texFelpudo();
  const grupo = (x, z, rot = 0, y = 0, p = cena) => { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = rot; p.add(g); return g; };
  // caixa com a BASE em y; centro em (x, z)
  const caixa = (w, h, d, m, x, y, z, p = cena, sombra = true) => { const me = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); me.position.set(x, y + h / 2, z); me.castShadow = sombra; me.receiveShadow = true; p.add(me); return me; };
  const caixaR = (w, h, d, m, x, y, z, p = cena, r = 0.04) => { const me = new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 2, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001)), m); me.position.set(x, y + h / 2, z); me.castShadow = true; me.receiveShadow = true; p.add(me); return me; };
  const cil = (r1, r2, h, m, x, y, z, p = cena, seg = 16) => { const me = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, seg), m); me.position.set(x, y + h / 2, z); me.castShadow = true; me.receiveShadow = true; p.add(me); return me; };
  const esf = (r, m, x, y, z, p = cena, sx = 1, sy = 1, sz = 1) => { const me = new THREE.Mesh(new THREE.SphereGeometry(r, 14, 10), m); me.position.set(x, y, z); me.scale.set(sx, sy, sz); me.castShadow = true; p.add(me); return me; };
  const plano = (w, h, m, x, y, z, ry = 0, p = cena) => { const me = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); me.position.set(x, y, z); me.rotation.y = ry; p.add(me); return me; };
  const basico = (map, extra = {}) => new THREE.MeshBasicMaterial({ map, toneMapped: false, ...extra });
  const emissivo = (cor, k = 1.4) => { const m = new THREE.MeshStandardMaterial({ color: cor, emissive: cor, emissiveIntensity: k, roughness: 0.5 }); neon.push(m); return m; };
  const colisor = (x, z, w, d) => colisores.push({ x0: x - w / 2, x1: x + w / 2, z0: z - d / 2, z1: z + d / 2 });
  function pool(x, z, r, cor, op = 0.4, y = 0.03) {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(r * 2, r * 2), new THREE.MeshBasicMaterial({ map: GLOW, color: cor, transparent: true, opacity: op, blending: THREE.AdditiveBlending, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.userData.op = op; cena.add(m); pools.push(m); return m;
  }

  // ---------- materiais comuns ----------
  const PRETO = mat('#17181c', 0.7, 0.2), CINZA = mat('#2f3238', 0.6, 0.3), METAL = mat('#9ea4ae', 0.35, 0.8), GRAFITE = mat('#232529', 0.55, 0.35), BRANCO = mat('#ece7dc', 0.7), CREME = mat('#e8dcc4', 0.8);
  const VASO = mat('#dcd3c4', 0.7), VASO_ESC = mat('#1a1b1e', 0.5), TERRA = mat('#2a1c12', 1);
  const VERDES = [mat('#2f7d45', 0.8), mat('#3c9a56', 0.8), mat('#256b3c', 0.8), mat('#4aa862', 0.8)];
  const madMat = (cor, rug = 0.5) => new THREE.MeshStandardMaterial({ color: cor, map: GRAO, roughness: rug, metalness: 0.05 });
  const pisoCor = (hex) => `#${new THREE.Color(hex).lerp(new THREE.Color('#2b2220'), 0.62).multiplyScalar(1.05).getHexString()}`;
  const escurece = (hex, k) => { const c = new THREE.Color(hex); c.multiplyScalar(k); return `#${c.getHexString()}`; };

  // ---------- fundo, plataforma, luzes gerais ----------
  const ceuDia = new THREE.Color(0xf0c690), ceuNoite = new THREE.Color(0x0c0912);
  cena.background = ceuNoite.clone();
  cena.fog = new THREE.Fog(0x0c0912, 80, 220);
  const baseM = new THREE.MeshStandardMaterial({ color: '#211a28', roughness: 0.95 });
  // plataforma geral sob as salas (calçada em tábuas escuras) e borda luminosa
  const plataforma = (x0, z0, x1, z1) => {
    const w = x1 - x0, d = z1 - z0;
    const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.3, d), new THREE.MeshStandardMaterial({ color: '#2a2230', roughness: 0.9 })); m.position.set((x0 + x1) / 2, -0.17, (z0 + z1) / 2); m.receiveShadow = true; cena.add(m);
    const topo = new THREE.Mesh(new THREE.PlaneGeometry(w, d), new THREE.MeshStandardMaterial({ map: rep(PISOTEX, w / 2.4, d / 2.4), color: '#8a6a5c', roughness: 0.85 })); topo.rotation.x = -Math.PI / 2; topo.position.set((x0 + x1) / 2, -0.015, (z0 + z1) / 2); topo.receiveShadow = true; cena.add(topo);
  };
  const NCOL = Math.ceil(equipe.filter((e) => e.slug !== GER).length / 2);   // salas por lado
  const ZULT = (Math.max(NCOL, 1) - 1) * PZ, ZFIM = ZULT + SD / 2 + 2.6;
  const FX0 = -(GW / 2 + 1.4), FX1 = GW / 2 + 1.4;
  plataforma(FX0, GZ - GD / 2 - 1.2, FX1, ZFIM);
  // chão de fora (400 x 400 m). "Mais leve" (20/11/2026): só o pedaço perto do prédio (até onde chegam a luz das salas e
  // a sombra) usa o material com luz; o resto — quase toda a tela na vista geral — usa uma cor pronta com o MESMO tom
  // (calculada da luz do céu + sol em definirNoite), sem fazer a conta das 16 luzes em cada pixel.
  const MARGEM = 14, BX0 = FX0 - MARGEM, BX1 = FX1 + MARGEM, BZ0 = GZ - GD / 2 - 1.2 - MARGEM, BZ1 = ZFIM + MARGEM;
  const chaoFora = (x0, z0, x1, z1, m) => { const me = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0), m); me.rotation.x = -Math.PI / 2; me.position.set((x0 + x1) / 2, -0.32, (z0 + z1) / 2); me.receiveShadow = m === baseM; cena.add(me); return me; };
  chaoFora(BX0, BZ0, BX1, BZ1, baseM);
  const baseLongeM = new THREE.MeshBasicMaterial({ color: '#000000' });
  // calibrado medindo os pixels dos dois lados da emenda (20/11/2026): à noite o tom escuro cai no "pé" da curva de cor
  // (ACES) e precisa deste reforço por canal para dar o mesmo pixel (17,8,8); de dia a conta pura já bate (223,179,116).
  const AJUSTE_CHAO = { noite: [1.55, 1.7, 1.4], dia: [1, 1, 1.03] };
  chaoFora(-200, -200, 200, BZ0, baseLongeM); chaoFora(-200, BZ1, 200, 200, baseLongeM);
  chaoFora(-200, BZ0, BX0, BZ1, baseLongeM); chaoFora(BX1, BZ0, 200, BZ1, baseLongeM);

  const hemi = new THREE.HemisphereLight(0xe0c8a8, 0x4a3a4a, 1.6); cena.add(hemi);
  const sol = new THREE.DirectionalLight(0xffdcb0, 1.15);
  sol.position.set(-10, 40, 22); sol.target.position.set(0, 0, -2); cena.add(sol.target);
  sol.castShadow = true; sol.shadow.mapSize.set(4096, 2048);
  Object.assign(sol.shadow.camera, { left: -30, right: 30, top: 20, bottom: -18, near: 5, far: 90 });
  sol.shadow.bias = -0.0004; sol.shadow.normalBias = 0.03; sol.shadow.radius = 4; cena.add(sol);

  // ---------- peças de decoração (todas recebem o grupo-pai p; coordenadas locais) ----------
  const FOLHA = (() => { const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.bezierCurveTo(0.95, 0.05, 0.85, 0.7, 0, 1); sh.bezierCurveTo(-0.85, 0.7, -0.95, 0.05, 0, 0);
    const g = new THREE.ExtrudeGeometry(sh, { depth: 0.012, bevelEnabled: false, curveSegments: 8 }); g.translate(0, 0, -0.006); g.computeVertexNormals(); return g; })();
  function folha(p, x, y, z, az, comp, inc, m) { const f = new THREE.Mesh(FOLHA, m); f.scale.set(comp * 0.46, comp, 1); f.rotation.order = 'YXZ'; f.rotation.set(-Math.PI / 2 + inc, -az - Math.PI / 2, 0); f.position.set(x, y, z); f.castShadow = true; p.add(f); return f; }
  function haste(p, a, b, m) { const d = new THREE.Vector3().subVectors(b, a), c = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.015, d.length(), 4), m); c.position.copy(a).addScaledVector(d, 0.5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize()); p.add(c); }
  function monstera(p, x, z, s = 1, y = 0, vaso = VASO) {
    cil(0.2 * s, 0.15 * s, 0.34 * s, vaso, x, y, z, p, 14); cil(0.19 * s, 0.19 * s, 0.03, TERRA, x, y + 0.33 * s, z, p, 12);
    const base = new THREE.Vector3(x, y + 0.34 * s, z);
    for (let i = 0; i < 9; i++) { const a = i * 2.4 + z * 3 + x, r = (0.1 + (i % 3) * 0.1) * s, h = (0.45 + (i % 4) * 0.13 + i * 0.035) * s; const mv = VERDES[i % 4];
      const topo = new THREE.Vector3(x + Math.cos(a) * r, y + 0.34 * s + h, z + Math.sin(a) * r);
      haste(p, base, topo, mv); folha(p, topo.x, topo.y, topo.z, a, (0.34 + (i % 3) * 0.04) * s, 0.15 + (i % 4) * 0.2, mv); }
  }
  function sansevieria(p, x, z, s = 1, y = 0, vaso = VASO_ESC) {
    cil(0.15 * s, 0.12 * s, 0.26 * s, vaso, x, y, z, p, 12);
    for (let i = 0; i < 7; i++) { const a = i * 1.1, h = (0.45 + (i % 3) * 0.2) * s; const c = new THREE.Mesh(new THREE.ConeGeometry(0.05 * s, h, 4), VERDES[(i + 2) % 4]); c.position.set(x + Math.cos(a) * 0.06 * s, y + 0.26 * s + h / 2, z + Math.sin(a) * 0.06 * s); c.rotation.z = Math.cos(a) * 0.16; c.rotation.x = Math.sin(a) * 0.16; c.castShadow = true; p.add(c); }
  }
  function suculenta(p, x, y, z, s = 1) { cil(0.06 * s, 0.045 * s, 0.07 * s, VASO, x, y, z, p, 10); for (let i = 0; i < 5; i++) { const a = i * 1.26; esf(0.045 * s, VERDES[i % 4], x + Math.cos(a) * 0.04 * s, y + 0.1 * s, z + Math.sin(a) * 0.04 * s, p, 1, 1.3, 1); } }
  function prateleira(p, x, y, z, comp, mad, luz, ry = 0) { // tábua de madeira com fita de LED por baixo
    const g = grupo(x, z, ry, y, p); caixa(comp, 0.035, 0.24, mad, 0, 0, 0, g); caixa(comp * 0.96, 0.012, 0.03, emissivo(luz, 1.6), 0, -0.012, -0.06, g, false);
    for (const sx of [-1, 1]) caixa(0.025, 0.16, 0.02, PRETO, sx * (comp / 2 - 0.12), -0.16, -0.1, g, false); return g;
  }
  function quadro(p, x, y, z, w, h, tex, ry = 0, cor = '#111') { // quadro emoldurado
    const g = grupo(x, z, ry, y, p); caixa(w + 0.05, h + 0.05, 0.035, mat(cor, 0.5), 0, -(h + 0.05) / 2, 0, g, false);
    plano(w, h, basico(tex), 0, -h / 2, 0.02, 0, g); return g;
  }
  function relogio(p, x, y, z, ry, mad) { const g = grupo(x, z, ry, y, p); const a = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.045, 24), mad); a.rotation.x = Math.PI / 2; g.add(a);
    const b = new THREE.Mesh(new THREE.TorusGeometry(0.2, 0.018, 6, 24), PRETO); b.position.z = 0.02; g.add(b);
    const mp = caixa(0.015, 0.12, 0.01, PRETO, 0.0, 0.0, 0.03, g, false); mp.rotation.z = -0.6; const mg = caixa(0.015, 0.16, 0.01, PRETO, 0, 0.0, 0.032, g, false); mg.rotation.z = 0.9; }
  function caneca(p, x, y, z, cor) { cil(0.04, 0.035, 0.09, mat(cor, 0.5), x, y, z, p, 10); }
  function livros(p, x, y, z, n = 4, ry = 0) { const g = grupo(x, z, ry, y, p); for (let i = 0; i < n; i++) caixa(0.04 + (i % 2) * 0.01, 0.2 + (i % 3) * 0.04, 0.15, mat(['#9a2c2c', '#2d5a7a', '#c9a33a', '#3f7a5a', '#6b4a8a', '#d8d0c0'][i % 6], 0.8), i * 0.05, 0, 0, g, false); }
  function fone(p, x, y, z, ry = 0) { const g = grupo(x, z, ry, y, p); caixa(0.02, 0.2, 0.02, PRETO, 0, 0, 0, g); const arco = new THREE.Mesh(new THREE.TorusGeometry(0.1, 0.012, 6, 14, Math.PI), PRETO); arco.position.set(0, 0.2, 0); g.add(arco); for (const s of [-1, 1]) cil(0.04, 0.04, 0.03, GRAFITE, s * 0.1, 0.12, 0, g, 10).rotation.z = Math.PI / 2; }
  function speaker(p, x, z, y, h = 0.26) { const g = grupo(x, z, 0, y, p); caixaR(0.15, h, 0.15, PRETO, 0, 0.05, 0, g, 0.01); cil(0.045, 0.045, 0.01, GRAFITE, 0, 0.05 + h * 0.62, 0.076, g, 12).rotation.x = Math.PI / 2; cil(0.025, 0.025, 0.01, GRAFITE, 0, 0.05 + h * 0.22, 0.076, g, 10).rotation.x = Math.PI / 2; cil(0.025, 0.04, 0.05, METAL, 0, 0, 0, g, 8); }
  function cadeira(p, x, z, rot, cor) { // cadeira ergonômica escura (base estrela, assento, encosto, apoios de braço)
    const g = grupo(x, z, rot, 0, p);
    for (let i = 0; i < 5; i++) { const a = i * 1.2566; const sp = caixa(0.34, 0.025, 0.04, GRAFITE, Math.cos(a) * 0.17, 0.08, Math.sin(a) * 0.17, g, false); sp.rotation.y = -a; esf(0.03, GRAFITE, Math.cos(a) * 0.34, 0.04, Math.sin(a) * 0.34, g); }
    cil(0.035, 0.035, 0.3, METAL, 0, 0.1, 0, g, 8); caixaR(0.5, 0.09, 0.5, PRETO, 0, 0.4, 0, g, 0.035);
    caixaR(0.46, 0.62, 0.07, mat('#26282d', 0.85), 0, 0.5, -0.27, g, 0.05).rotation.x = -0.1; caixaR(0.3, 0.14, 0.06, mat('#303339', 0.85), 0, 1.08, -0.3, g, 0.04);
    for (const s of [-1, 1]) { caixa(0.04, 0.2, 0.04, GRAFITE, s * 0.27, 0.5, -0.04, g, false); caixaR(0.06, 0.03, 0.28, PRETO, s * 0.27, 0.7, -0.05, g, 0.01); }
    if (cor) caixa(0.36, 0.03, 0.05, emissivo(cor, 0.9), 0, 0.9, -0.235, g, false);
    return g;
  }
  function monitor(p, x, y, z, w, h, tela, ry = 0) { // monitor voltado para +z local (para a câmera)
    const g = grupo(x, z, ry, y, p);
    caixa(0.06, 0.2, 0.05, METAL, 0, 0, -0.04, g); caixa(0.3, 0.015, 0.2, METAL, 0, 0, -0.02, g, false);
    caixaR(w + 0.04, h + 0.04, 0.04, PRETO, 0, 0.18, -0.02, g, 0.012);
    const t = plano(w, h, basico(tela), 0, 0.18 + (h + 0.04) / 2, 0.003, 0, g); t.userData.tela = true;
    return g;
  }
  function tablet(p, x, y, z, ry, tela) { const g = grupo(x, z, ry, y, p); const pv = grupo(0, 0, 0, 0.0, g); pv.rotation.x = -0.35; caixaR(0.26, 0.19, 0.012, PRETO, 0, 0.0, 0, pv, 0.01); plano(0.24, 0.17, basico(tela), 0, 0.095, 0.0065, 0, pv); caixa(0.18, 0.012, 0.05, GRAFITE, 0, 0, 0.06, g, false); }
  function tapeteFelpudo(p, x, z, w, d, cor) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, 0.035, d), new THREE.MeshStandardMaterial({ map: rep(FELPUDO, 1, 1), color: cor, roughness: 1 })); m.position.set(x, 0.02, z); m.receiveShadow = true; p.add(m); return m; }
  function janelaOeste(p, z, y, w, h, luz, xw) { // janela na parede oeste (face voltada para leste)
    const g = grupo(xw, z, Math.PI / 2, y, p);
    caixa(w + 0.2, h + 0.2, 0.04, CREME, 0, -0.1, -0.005, g, false);
    plano(w, h, basico(texJanela(luz)), 0, h / 2, 0.02, 0, g);
    caixa(0.05, h, 0.05, CREME, 0, 0, 0.03, g, false); caixa(w, 0.05, 0.05, CREME, 0, h * 0.5 - 0.02, 0.03, g, false);
    caixa(w + 0.26, 0.06, 0.12, CREME, 0, -0.14, 0.04, g, false);
    return g;
  }
  function estanteMetal(p, x, z, comp, mad, prof = 0.4) { // estante de piso: 2 tábuas de madeira e armação preta (como a da referência)
    const g = grupo(x, z, 0, 0, p);
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) caixa(0.03, 0.95, 0.03, PRETO, sx * (prof / 2 - 0.02), 0, sz * (comp / 2 - 0.02), g, false);
    for (const yy of [0.34, 0.78]) caixa(prof, 0.035, comp, mad, 0, yy, 0, g);
    return g;
  }
  const TECLADO_TEX = canvasTex(128, 64, (g, w, h) => { g.fillStyle = '#16171b'; g.fillRect(0, 0, w, h); g.fillStyle = '#34363d'; for (let r = 0; r < 4; r++) for (let c = 0; c < 13; c++) g.fillRect(4 + c * 9.4, 5 + r * 14, 7.5, 11); });
  TECLADO_TEX.userData.noflip = true;
  function teclado(p, x, y, z, cor) { const g = grupo(x, z, 0, y, p); caixaR(0.43, 0.02, 0.15, PRETO, 0, 0, 0, g, 0.008); plano(0.4, 0.13, new THREE.MeshBasicMaterial({ map: TECLADO_TEX, toneMapped: false }), 0, 0.0215, 0, 0, g).rotation.x = -Math.PI / 2; if (cor) caixa(0.42, 0.006, 0.01, emissivo(cor, 1.4), 0, 0.0, 0.08, g, false); }
  function mouse(p, x, y, z) { caixaR(0.06, 0.025, 0.1, PRETO, x, y, z, p, 0.02); }

  // ---------- ambiente de uma salinha ----------
  const salaBase = new Map(); // slug -> info
  function construirSala(cfg) {
    const { x: cx, z: cz, pal, slug } = cfg, S = cfg.espelho ? -1 : 1, w = cfg.w ?? SW, d = cfg.d ?? SD, H = cfg.altura ?? HP, premium = !!cfg.premium;
    const g = grupo(cx, cz, 0, 0, cena); if (S < 0) g.scale.x = -1;   // salas do lado direito: espelhadas (aberto para o corredor, que fica a oeste)
    const col = (lx, lz, ww, dd) => colisor(cx + S * lx, cz + lz, ww, dd);
    const MAD = madMat(pal.madeira), MAD_ESC = madMat(escurece(pal.madeira, 0.55), 0.55), MAD_CL = madMat(escurece(pal.madeira, 1.18), 0.45);
    const PAR = mat(pal.parede, 0.92), PAR_ESC = mat(escurece(pal.parede, 0.7), 0.92);
    const x0 = -w / 2, z0 = -d / 2;
    // ---- chão: laje com borda de madeira, piso escuro de tábuas ----
    caixa(w, 0.26, d, new THREE.MeshStandardMaterial({ color: escurece(pal.madeira, 0.5), map: GRAO, roughness: 0.6 }), 0, -0.27, 0, g);
    const piso = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.12, d - 0.12), new THREE.MeshStandardMaterial({ map: rep(PISOTEX, (w - 0.12) / 1.6, (d - 0.12) / 1.6), color: pisoCor(pal.madeira), roughness: 0.55 }));
    piso.rotation.x = -Math.PI / 2; piso.position.y = 0.005; piso.receiveShadow = true; g.add(piso);
    caixa(w + 0.04, 0.05, 0.07, MAD, 0, -0.045, d / 2 + 0.01, g, false); caixa(0.07, 0.05, d + 0.04, MAD, w / 2 + 0.01, -0.045, 0, g, false);   // frisos de madeira nas bordas abertas (sul e leste)
    // placa com o nome da função na frente da laje (face sul)
    if (cfg.placa) { plano(w * 0.7, 0.2, basico(texTexto(cfg.placa, '', pal.luz, escurece(pal.madeira, 0.35), 1024, 128)), 0, -0.14, d / 2 + 0.002, 0, g); }

    // ---- paredes (grupo próprio para abaixar quando a câmera passa por trás) ----
    const tam = (obj) => { obj.userData.dinamico = true; return obj; };
    const parN = tam(grupo(0, z0, 0, 0, g)), parO = tam(grupo(x0, 0, 0, 0, g));
    // norte (fundo): painel escuro + capa clara
    caixa(w + 0.12, H, 0.12, PAR, 0, 0, -0.0, parN); caixa(w + 0.16, 0.05, 0.16, CREME, 0, H, 0, parN, false); caixa(w + 0.12, 0.08, 0.14, PAR_ESC, 0, 0, 0.0, parN, false);
    // oeste (lateral): painel escuro + capa clara
    caixa(0.12, H, d, PAR, 0, 0, 0, parO); caixa(0.16, 0.05, d + 0.16, CREME, 0, H, 0, parO, false); caixa(0.14, 0.08, d, PAR_ESC, 0, 0, 0, parO, false);
    // ---- parede de ripas atrás da mesa (norte) ----
    const rx0 = -0.95, rx1 = w / 2 - 0.2;           // do x -0.95 até perto da quina leste
    { const n = Math.floor((rx1 - rx0) / 0.13);
      caixa(rx1 - rx0, H - 0.1, 0.03, PAR_ESC, (rx0 + rx1) / 2, 0.05, 0.075, parN, false);
      for (let i = 0; i < n; i++) { const xx = rx0 + 0.065 + i * 0.13; caixa(0.085, H - 0.1, 0.05, MAD, xx, 0.05, 0.1, parN, false); }
      caixa(0.06, H - 0.1, 0.1, MAD_ESC, rx0 - 0.03, 0.05, 0.1, parN, false);
      caixa(rx1 - rx0, 0.03, 0.02, emissivo(pal.luz, 1.7), (rx0 + rx1) / 2, 0.07, 0.13, parN, false); } // fita de LED no rodapé das ripas
    // ---- janela na parede oeste ----
    janelaOeste(parO, -0.15, 0.7, 1.05, 1.45, pal.luz, 0.062);
    // ---- mesa de canto longa (tampo de madeira), gaveteiro preto, perna de painel ----
    const dz = z0 + 0.4 + 0.02, dl = w - 1.4, dxc = x0 + 1.05 + dl / 2 + 0.1;   // desk center
    const mesa = grupo(0, 0, 0, 0, g);
    caixaR(dl, 0.05, 0.76, MAD, dxc, 0.72, dz, mesa, 0.012);
    const gx = dxc + dl / 2 - 0.27;
    caixaR(0.5, 0.72, 0.7, PRETO, gx, 0.0, dz, mesa, 0.02);
    for (let i = 0; i < 6; i++) { caixa(0.46, 0.004, 0.012, mat('#3b3e46'), gx, 0.07 + i * 0.105, dz + 0.355, mesa, false); caixa(0.12, 0.012, 0.012, METAL, gx, 0.115 + i * 0.105, dz + 0.362, mesa, false); }
    caixa(0.04, 0.72, 0.66, GRAFITE, dxc - dl / 2 + 0.06, 0, dz, mesa);
    caixa(dl - 0.6, 0.45, 0.02, PAR_ESC, dxc - 0.28, 0.27, dz - 0.36, mesa, false);
    const ty = 0.77, tx = 0.0; // tampo termina em y=0.77
    col(dxc, dz, dl, 0.78);
    // tapete de mesa + teclado + mouse
    caixaR(1.15, 0.008, 0.5, mat('#17181b', 0.95), dxc - 0.2, ty, dz + 0.0, mesa, 0.004);
    const MON_X = dxc - 0.22;
    teclado(mesa, MON_X - 0.1, ty + 0.008, dz + 0.12, pal.luz); mouse(mesa, MON_X + 0.34, ty + 0.008, dz + 0.1);
    // base elevada (riser) de madeira sob o monitor
    caixa(0.9, 0.07, 0.2, MAD_ESC, MON_X, ty, dz - 0.2, mesa); caixa(0.9, 0.012, 0.02, emissivo(pal.luz, 1.4), MON_X, ty + 0.03, dz - 0.09, mesa, false);
    const tela = texTela(cfg.tela, pal.luz, 512, 288, 0);
    if (cfg.tela === 'timeline' || cfg.tela === 'onda') telasVivas.push({ tex: tela, tipo: cfg.tela, cor: pal.luz, w: 512, h: 288 });
    monitor(mesa, MON_X, ty + 0.07, dz - 0.2, 0.86, 0.5, tela, 0);
    speaker(mesa, MON_X - 0.68, dz - 0.18, ty, 0.3); speaker(mesa, MON_X + 0.72, dz - 0.2, ty, 0.3);
    tablet(mesa, MON_X + 0.5, ty + 0.008, dz + 0.2, 0.2, texTela(cfg.tela2 || 'paisagem', pal.luz, 256, 160));
    fone(mesa, MON_X - 0.62, ty, dz + 0.1, 0.4); caneca(mesa, MON_X - 0.45, ty + 0.0, dz - 0.05, pal.luz);
    // relógio digital + caneca
    { const rd = grupo(MON_X + 0.65, dz + 0.02, 0, ty + 0.0, mesa); caixaR(0.07, 0.12, 0.03, PRETO, 0, 0, 0, rd, 0.01); plano(0.05, 0.1, basico(canvasTex(32, 64, (c, ww, hh) => { c.fillStyle = '#e8e4dc'; c.fillRect(0, 0, ww, hh); c.fillStyle = '#111'; c.font = 'bold 22px sans-serif'; c.textAlign = 'center'; c.fillText('23', 16, 26); c.fillText('33', 16, 54); })), 0, 0.06, 0.017, 0, rd); }
    // ---- cadeira (o agente senta aqui, de frente para a mesa = norte) ----
    const sx = MON_X, sz = dz + 0.82;
    cadeira(g, sx, sz, ROT_CADEIRA, pal.luz);
    // ---- prateleiras na parede norte com plantas, objetos e quadros ----
    const luz = pal.luz;
    prateleira(parN, x0 + 0.95, 1.78, 0.15, 1.5, MAD, luz); monstera(parN, x0 + 1.45, 0.17, 0.62, 1.82); livros(parN, x0 + 0.6, 1.815, 0.15, 3);
    prateleira(parN, 1.35, 1.2, 0.15, 1.3, MAD, luz); sansevieria(parN, 0.95, 0.15, 0.85, 1.24); caneca(parN, 1.5, 1.235, 0.15, '#d8d2c4'); caneca(parN, 1.65, 1.235, 0.15, '#2a2a2e'); suculenta(parN, 1.9, 1.24, 0.15, 0.9);
    quadro(parN, x0 + 1.0, 1.7, 0.075, 0.34, 0.46, texPoster(cfg.q1[0], pal.luz)); quadro(parN, x0 + 1.0, 1.15, 0.075, 0.34, 0.46, texPoster(cfg.q1[1], pal.luz));
    quadro(parN, 1.6, 2.4, 0.075, 0.3, 0.4, texPoster(cfg.q2[0], pal.luz)); quadro(parN, 1.1, 2.3, 0.075, 0.24, 0.3, texPoster(cfg.q2[1], pal.luz)); quadro(parN, 2.0, 2.2, 0.075, 0.22, 0.3, texPoster(cfg.q2[2], pal.luz));
    relogio(parN, 0.45, 2.2, 0.1, 0, MAD);
    // ---- parede oeste: quadro e estante de piso com plantas ----
    quadro(parO, 0.075, 2.3, 1.2, 0.36, 0.5, texPoster(cfg.q3, pal.luz), Math.PI / 2);
    estanteMetal(g, x0 + 0.35, 1.25, 1.35, MAD); monstera(g, x0 + 0.35, 1.0, 0.8, 0.79); monstera(g, x0 + 0.35, 1.65, 0.7, 0.79, VASO_ESC); suculenta(g, x0 + 0.35, 0.375, 1.3, 1);
    monstera(g, x0 + 0.38, 1.25, 0.95, 0, VASO_ESC); col(x0 + 0.35, 1.25, 0.45, 1.4);
    // plantas de chão grandes
    monstera(g, x0 + 0.42, -0.95, 1.15); sansevieria(g, w / 2 - 0.3, 0.9, 1.15); col(w / 2 - 0.3, 0.9, 0.35, 0.35);
    // ---- tapete felpudo ----
    tapeteFelpudo(g, 0.3, 0.55, 2.7, 2.1, pal.tapete);
    // ---- luz quente da sala (+ poça no chão) ----
    const ponto = new THREE.PointLight(new THREE.Color(pal.luz).lerp(new THREE.Color('#ffc68a'), 0.55), 9, 7.5, 2); ponto.position.set(cx + S * 0.2, 2.0, cz - 0.4); ponto.userData.k = 9; cena.add(ponto); luzesPonto.push(ponto);
    pool(cx + S * 0.3, cz + 0.4, 3.0, pal.luz, 0.09); pool(cx + S * MON_X, cz + dz + 0.2, 1.4, pal.luz, 0.12, 0.8);
    // ---- registro das paredes que abaixam ----
    paredes.push({ g: parN, cx: cx, cz: cz + z0, nx: 0, nz: 1, escala: 1 }, { g: parO, cx: cx + S * x0, cz: cz, nx: S, nz: 0, escala: 1 });
    // colisores das paredes (finos e longos: servem à câmera 3ª pessoa)
    colisor(cx, cz + z0, w + 0.12, 0.14); colisor(cx + S * x0, cz, 0.14, d);
    // espelhado: desfaz o espelho nos textos (telas, quadros, letreiros)
    if (S < 0) { const vistos = new Set(); g.traverse((o) => { const m = o.material; if (o.isMesh && m && m.isMeshBasicMaterial && m.map && !m.map.userData.noflip && !vistos.has(m.map)) { vistos.add(m.map); m.map.wrapS = THREE.RepeatWrapping; m.map.repeat.x = -m.map.repeat.x; m.map.offset.x = Math.abs(m.map.repeat.x); m.map.needsUpdate = true; } }); }
    return { S, col, g, parN, parO, mesa, MON_X, dz, ty, MAD, MAD_ESC, MAD_CL, PAR, tela, x0, z0, w, d, sx, sz };
  }

  // ---------- peças de função (cada agente tem algo seu) ----------
  function extrasInstagram(s, p, pal, g) { // anel de luz + celular em tripé, letreiro neon de coração, grade de fotos
    const { MON_X, dz, ty } = s, m = s.mesa;
    { const an = grupo(MON_X + 1.05, dz + 0.1, 0, ty, m); cil(0.01, 0.01, 0.5, METAL, 0, 0, 0, an, 6); const t = new THREE.Mesh(new THREE.TorusGeometry(0.16, 0.018, 8, 22), emissivo('#ffffff', 1.6)); t.position.y = 0.58; an.add(t); caixaR(0.07, 0.13, 0.01, PRETO, -0.0, 0.52, 0.0, an, 0.01); cil(0.06, 0.07, 0.03, PRETO, 0, 0, 0, an, 10); }
    plano(0.9, 0.9, basico(texNeon('coracao', '#ff3d8b'), { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }), 0.07, 1.55, -1.5, Math.PI / 2, s.parO);
    quadro(s.parO, 0.075, 2.05, 1.8, 0.46, 0.46, texPoster('grade', pal.luz), Math.PI / 2);
  }
  function extrasSocial(s, p, pal, g) { // quadro de planejamento + segundo celular + post-its
    quadro(s.parO, 0.075, 2.0, -1.5, 0.9, 0.6, texCalendario(pal.luz), Math.PI / 2, '#1a1a1a');
    const { MON_X, dz, ty } = s, m = s.mesa;
    for (let i = 0; i < 3; i++) { const pi = caixa(0.07, 0.003, 0.07, mat(['#ffd84a', '#7be0a0', '#ff8ab0'][i], 0.9), MON_X - 0.15 + i * 0.09, ty + 0.0, dz + 0.3, m, false); pi.rotation.y = 0.2 * i; }
    { const ph = grupo(MON_X + 0.95, dz + 0.15, -0.3, ty, m); caixaR(0.07, 0.14, 0.008, PRETO, 0, 0.04, 0, ph, 0.01).rotation.x = -0.3; plano(0.062, 0.125, basico(texTela('feed', pal.luz, 128, 256)), 0, 0.075, 0.0).rotation.x = -0.3; ph.add(ph.children[ph.children.length - 1]); }
    plano(0.6, 0.6, basico(texNeon('ar', pal.luz), { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }), 0.07, 1.45, 1.8, Math.PI / 2, s.parO);
  }
  function extrasGanchos(s, p, pal, g) { // gancho neon, linha com iscas, caixa de ideias
    plano(1.1, 1.1, basico(texNeon('gancho', pal.luz), { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }), 0.07, 1.5, -1.5, Math.PI / 2, s.parO);
    const { MON_X, dz, ty } = s, m = s.mesa;
    { const cx2 = grupo(MON_X + 1.0, dz + 0.1, 0.3, ty, m); caixaR(0.2, 0.12, 0.16, mat('#3a2a1c', 0.7), 0, 0, 0, cx2, 0.01); caixa(0.2, 0.03, 0.16, mat('#d6a94a', 0.5, 0.4), 0, 0.12, 0, cx2, false); for (let i = 0; i < 3; i++) { const a = new THREE.Mesh(new THREE.TorusGeometry(0.03, 0.006, 5, 10, Math.PI * 1.4), METAL); a.position.set(-0.05 + i * 0.05, 0.17, 0); cx2.add(a); } }
    for (let i = 0; i < 6; i++) { const e = new THREE.Mesh(new THREE.TorusGeometry(0.025, 0.006, 5, 10, Math.PI * 1.4), METAL); e.position.set(0.08, 1.2 + (i % 3) * 0.12, 1.55 + (i % 2) * 0.12); e.rotation.y = Math.PI / 2; s.parO.add(e); }
  }
  function extrasFrases(s, p, pal, g) { // pilha de livros, abajur e quadros de frase
    const { MON_X, dz, ty } = s, m = s.mesa;
    livros(m, MON_X + 0.98, ty, dz + 0.0, 5, 0.3); caixa(0.22, 0.03, 0.16, mat('#2d5a7a', 0.8), MON_X + 1.0, ty + 0.2, dz + 0.0, m, false);
    quadro(s.parO, 0.075, 2.1, -1.55, 0.42, 0.56, texPoster('aspas', pal.luz), Math.PI / 2); quadro(s.parO, 0.075, 1.45, -1.55, 0.34, 0.46, texPoster('aspas', '#ffffff'), Math.PI / 2);
    plano(0.7, 0.7, basico(texNeon('aspas', pal.luz), { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }), 0.07, 1.5, 1.8, Math.PI / 2, s.parO);
    { const ab = grupo(MON_X - 0.95, dz + 0.1, 0, ty, m); cil(0.07, 0.08, 0.02, PRETO, 0, 0, 0, ab, 10); cil(0.008, 0.008, 0.32, METAL, 0, 0.02, 0, ab, 4); const c = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.1, 12, 1, true), emissivo(pal.luz, 1.2)); c.material.side = THREE.DoubleSide; c.position.y = 0.4; ab.add(c); }
    if (KIT.books) { /* livros do pacote CC0 na estante */ }
  }
  function extrasDesigner(s, p, pal, g) { // cavalete com tela de arte, mesa digitalizadora, paleta de cores
    const { MON_X, dz, ty } = s, m = s.mesa;
    { const cv = grupo(s.x0 + 0.75, 0.2 + 0.0, 0.5, 0, g); for (const a of [-1, 0, 1]) { const pr = caixa(0.03, 1.5, 0.03, MAD_ESCURA(s), a * 0.3, 0, a === 0 ? -0.15 : 0.1, cv, false); pr.rotation.z = a * 0.0; pr.rotation.x = a === 0 ? -0.12 : 0.08; }
      caixa(0.7, 0.55, 0.03, BRANCO, 0, 0.6, 0.0, cv); plano(0.64, 0.48, basico(texPoster('cores', pal.luz)), 0, 0.88, 0.02, 0, cv); s.col(s.x0 + 0.75, 0.2, 0.7, 0.5); }
    for (let i = 0; i < 6; i++) caixa(0.07, 0.006, 0.07, mat(`hsl(${i * 60},70%,58%)`, 0.7), MON_X - 0.95 + (i % 3) * 0.08, ty + 0.0, dz + 0.3 + Math.floor(i / 3) * 0.08, m, false);
    quadro(s.parO, 0.075, 2.05, 1.8, 0.46, 0.36, texPoster('sol', pal.luz), Math.PI / 2);
    caixaR(0.34, 0.012, 0.22, PRETO, MON_X + 0.98, ty + 0.0, dz + 0.3, m, 0.008);
    cil(0.006, 0.006, 0.14, METAL, MON_X + 0.9, ty + 0.014, dz + 0.3, m, 4).rotation.z = 1.2;
  }
  function extrasVideo(s, p, pal, g) { // segundo monitor com timeline, câmera em tripé, claquete, rolo de filme
    const { MON_X, dz, ty } = s, m = s.mesa;
    const t2 = texTela('timeline', pal.luz, 512, 288, 0);
    monitor(m, MON_X - 0.95, ty + 0.0, dz - 0.18, 0.5, 0.3, texTela('paisagem', pal.luz, 256, 144), 0.35);
    telasVivas.push({ tex: t2, tipo: 'timeline', cor: pal.luz, w: 512, h: 288, acc: 0 });
    // trocar a tela principal pela viva (animada)
    s.tela.map = t2; s.tela.needsUpdate = true;
    { const tp = grupo(s.x0 + 0.65, 0.95, 0.9, 0, g); for (let a = 0; a < 3; a++) { const pv = grupo(0, 0, a * 2.094, 0, tp); const leg = new THREE.Mesh(new THREE.BoxGeometry(0.025, 1.0, 0.025), METAL); leg.position.set(0.12, 0.5, 0); leg.rotation.z = 0.24; leg.castShadow = true; pv.add(leg); }
      caixaR(0.26, 0.17, 0.16, PRETO, 0, 1.0, 0, tp, 0.02); cil(0.06, 0.07, 0.12, GRAFITE, 0.0, 1.07, 0.16, tp, 12).rotation.x = Math.PI / 2; s.col(s.x0 + 0.65, 0.95, 0.4, 0.4); }
    { const cl = grupo(MON_X + 1.0, dz + 0.3, 0.5, ty, m); caixa(0.2, 0.13, 0.015, PRETO, 0, 0, 0, cl, false); const topo = caixa(0.2, 0.035, 0.015, PRETO, 0, 0.13, 0, cl, false); topo.rotation.z = 0.25; for (let i = 0; i < 4; i++) { const f = caixa(0.025, 0.035, 0.017, BRANCO, -0.08 + i * 0.05, 0.135, 0.0, cl, false); f.rotation.z = 0.25; } }
    quadro(s.parO, 0.075, 2.05, 1.8, 0.46, 0.34, texPoster('play', pal.luz), Math.PI / 2);
  }
  function extrasPalestras(s, p, pal, g) { // púlpito com microfone, holofote, plaquinha
    const { MON_X, dz, ty } = s, m = s.mesa;
    { const pu = grupo(s.x0 + 0.65, 0.65, Math.PI / 2, 0, g); caixaR(0.5, 0.95, 0.38, madMat('#5a3320'), 0, 0, 0, pu, 0.02); caixa(0.52, 0.04, 0.4, MAD_ESCURA(s), 0, 0.95, 0, pu); cil(0.01, 0.01, 0.4, METAL, 0.12, 0.99, 0.0, pu, 5); cil(0.025, 0.025, 0.1, PRETO, 0.12, 1.39, 0.02, pu, 10); plano(0.28, 0.2, basico(texTexto('FALA', '', pal.luz, '#1a0d0e', 256, 128)), 0, 0.5, 0.195, 0, pu); s.col(s.x0 + 0.65, 0.65, 0.4, 0.5); }
    { const ho = grupo(s.x0 + 0.3, 0.65, 0, 0, g); cil(0.01, 0.01, 1.7, METAL, 0, 0, 0, ho, 5); const cone = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.18, 14, 1, true), emissivo('#fff1c9', 1.8)); cone.material.side = THREE.DoubleSide; cone.position.set(0.12, 1.75, 0); cone.rotation.z = -1.1; ho.add(cone); pool(s.x0 + 0.65, 0.65, 0.9, '#fff1c9', 0.35, 0.04); }
    quadro(s.parO, 0.075, 2.05, 1.8, 0.46, 0.34, texPoster('onda', pal.luz), Math.PI / 2);
    cil(0.03, 0.03, 0.01, mat('#d8b13a', 0.3, 0.9), MON_X + 1.0, ty, dz + 0.2, m, 10); cil(0.015, 0.025, 0.14, mat('#d8b13a', 0.3, 0.9), MON_X + 1.0, ty + 0.01, dz + 0.2, m, 10);
  }
  function extrasPodcast(s, p, pal, g) { // microfone com braço, espuma acústica, luz NO AR
    const { MON_X, dz, ty } = s, m = s.mesa;
    { const mg = grupo(MON_X + 0.75, dz + 0.3, 0, ty, m); cil(0.05, 0.05, 0.04, PRETO, 0, 0, 0, mg, 10); cil(0.012, 0.012, 0.4, METAL, 0, 0.03, 0, mg, 6); const br = grupo(0, 0.42, 0, 0, mg); br.rotation.y = 1.0; caixa(0.02, 0.02, 0.45, METAL, 0, 0, 0.22, br, false); cil(0.035, 0.035, 0.14, GRAFITE, 0, -0.07, 0.46, br, 12); cil(0.06, 0.06, 0.005, mat('#2a2a2e'), 0, 0.0, 0.46, br, 16).position.y = 0.0; }
    const espuma = new THREE.MeshStandardMaterial({ map: canvasTex(64, 64, (c) => { c.fillStyle = '#15161c'; c.fillRect(0, 0, 64, 64); for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) { const gr = c.createLinearGradient(i * 32, j * 32, i * 32 + 32, j * 32 + 32); gr.addColorStop(0, '#3a3c46'); gr.addColorStop(1, '#0e0f13'); c.fillStyle = gr; c.beginPath(); c.moveTo(i * 32 + 16, j * 32 + 2); c.lineTo(i * 32 + 30, j * 32 + 16); c.lineTo(i * 32 + 16, j * 32 + 30); c.lineTo(i * 32 + 2, j * 32 + 16); c.fill(); } }), roughness: 0.95 });
    for (const zz of [-1.5, 1.0, 1.65]) for (const yy of [1.5, 2.05]) plano(0.55, 0.55, espuma, 0.07, yy, zz, Math.PI / 2, s.parO);
    plano(0.6, 0.22, basico(texTexto('NO AR', '', '#ff3b47', '#2a0508', 256, 96)), 0.07, 2.36, -0.15, Math.PI / 2, s.parO);
    quadro(s.parO, 0.075, 2.05, 1.8, 0.46, 0.34, texPoster('rec', '#ff3b47'), Math.PI / 2);
  }
  function MAD_ESCURA(s) { return s.MAD_ESC; }
  const EXTRAS = { 'especialista-instagram': extrasInstagram, 'social-media': extrasSocial, 'especialista-ganchos': extrasGanchos, 'especialista-frases': extrasFrases, 'web-designer': extrasDesigner, 'editor-de-video': extrasVideo, 'editor-de-palestras': extrasPalestras, 'editor-viral-podcast': extrasPodcast };
  // configuração de cada sala: tela principal, 2ª tela (tablet), quadros
  const CONFIG = {
    'especialista-instagram': { tela: 'feed', tela2: 'paisagem', q1: ['ux', 'sol'], q2: ['grade', 'tipo', 'play'], q3: 'cores', placa: 'INSTAGRAM' },
    'social-media':           { tela: 'agenda', tela2: 'feed', q1: ['tipo', 'grade'], q2: ['ux', 'sol', 'cores'], q3: 'grade', placa: 'SOCIAL MEDIA' },
    'especialista-ganchos':   { tela: 'gancho', tela2: 'paisagem', q1: ['gancho', 'rec'], q2: ['play', 'tipo', 'aspas'], q3: 'gancho', placa: 'GANCHOS' },
    'especialista-frases':    { tela: 'frase', tela2: 'frase', q1: ['aspas', 'tipo'], q2: ['sol', 'aspas', 'ux'], q3: 'tipo', placa: 'FRASES' },
    'web-designer':           { tela: 'arte', tela2: 'arte', q1: ['cores', 'ux'], q2: ['tipo', 'sol', 'grade'], q3: 'cores', placa: 'DESIGN' },
    'editor-de-video':        { tela: 'timeline', tela2: 'paisagem', q1: ['play', 'sol'], q2: ['rec', 'tipo', 'ux'], q3: 'play', placa: 'EDIÇÃO DE VÍDEO' },
    'editor-de-palestras':    { tela: 'palco', tela2: 'onda', q1: ['onda', 'aspas'], q2: ['rec', 'ux', 'tipo'], q3: 'onda', placa: 'PALESTRAS' },
    'editor-viral-podcast':   { tela: 'onda', tela2: 'onda', q1: ['rec', 'onda'], q2: ['onda', 'play', 'tipo'], q3: 'rec', placa: 'PODCAST' },
  };

  // ---------- equipe e salas visíveis ----------
  const gerente = equipe.find((e) => e.slug === GER) || equipe[0];
  const visiveis = ORDEM_FILEIRA.filter((sl) => equipe.some((e) => e.slug === sl));
  // agentes extras (reativados pelo CEO em agentes-visiveis.json) que não têm sala própria: ganham salas extras no fim da fileira
  const extras = equipe.filter((e) => e !== gerente && !ORDEM_FILEIRA.includes(e.slug)).map((e) => e.slug);
  const fileira = [...visiveis, ...extras];
  const PAL_EXTRA = ['#e06bd0', '#6bd0e0', '#d0e06b', '#e0976b', '#6be09b', '#9b6be0'];
  const salas = {}, pois = [], nos = [], viz = [], N = {};
  const no = (nome, x, z) => { nos.push({ x, z }); viz.push([]); N[nome] = nos.length - 1; return nos.length - 1; };
  const lig = (a, b) => { viz[N[a] ?? a].push(N[b] ?? b); viz[N[b] ?? b].push(N[a] ?? a); };
  const n0 = fileira.length, porLado = Math.ceil(n0 / 2);
  const infoSalas = [];
  const zRow = (j) => j * PZ;
  for (let j = 0; j < porLado; j++) no(`C${j}`, 0, zRow(j) + 0.6);
  for (let j = 0; j < porLado - 1; j++) lig(`C${j}`, `C${j + 1}`);
  fileira.forEach((slug, i) => {
    const ag = equipe.find((e) => e.slug === slug);
    const lado = i < porLado ? -1 : 1, j = i < porLado ? i : i - porLado, Sg = -lado;   // lado -1 = esquerda (oeste), +1 = direita (leste, espelhada)
    const cx = lado * COL_X, cz = zRow(j);
    const pal = PALETAS[slug] || { nome: 'extra', parede: '#26232e', madeira: PAL_EXTRA[(i) % PAL_EXTRA.length], luz: PAL_EXTRA[(i + 2) % PAL_EXTRA.length], tapete: '#bbb8c0' };
    const cfg = { x: cx, z: cz, pal, slug, espelho: lado > 0, ...(CONFIG[slug] || { tela: 'brain', tela2: 'agenda', q1: ['ux', 'sol'], q2: ['tipo', 'grade', 'play'], q3: 'cores', placa: String(ag.nome || slug).toUpperCase() }) };
    const s = construirSala(cfg);
    (EXTRAS[slug] || (() => {}))(s, s.g, pal, s.g);
    const wx = (lx) => cx + Sg * lx;    // x local (leste = lado do corredor) → mundo
    SALAS[slug] = { nome: `Sala ${ag.cargo || ag.nome}`, x0: cx - SW / 2, x1: cx + SW / 2, z0: cz - SD / 2, z1: cz + SD / 2 };
    no(`R${i}`, wx(0.95), cz + 0.6); no(`F${i}`, wx(2.8), cz + 0.6);
    lig(`R${i}`, `F${i}`); lig(`F${i}`, `C${j}`);
    no(`W${i}`, wx(-1.2), cz + 0.2); lig(`R${i}`, `W${i}`);
    no(`P${i}`, wx(1.55), cz + 1.2); lig(`R${i}`, `P${i}`);
    salas[slug] = { zona: `sala-${slug}`, baia: `Sala ${ag.nome}`, assento: { x: wx(s.sx), z: cz + s.sz, rot: ROT_CADEIRA, y: 0.49 }, lado: { x: wx(0.95), z: cz }, no: N[`R${i}`] };
    pois.push({ x: wx(-1.55), z: cz + 0.2, rot: Sg > 0 ? -Math.PI / 2 : Math.PI / 2, nome: 'janela', no: N[`W${i}`] }, { x: wx(1.95), z: cz + 1.2, rot: Sg > 0 ? Math.PI / 2 : -Math.PI / 2, nome: 'planta', no: N[`P${i}`] });
    infoSalas.push({ slug, cx, cz });
  });
  // corredor central: piso de carpete com borda dourada, luzes quentes, luminárias e plantas
  {
    const zi = GZ + GD / 2, zf = ZFIM - 1.0, cl = zf - zi;
    const tx = canvasTex(256, 512, (c, ww, hh) => { c.fillStyle = '#5a1f26'; c.fillRect(0, 0, ww, hh); for (let k = 0; k < 4000; k++) { const v = alea(); c.fillStyle = v > 0.5 ? `rgba(255,160,140,${(v - 0.5) * 0.12})` : `rgba(0,0,0,${(0.5 - v) * 0.3})`; c.fillRect(alea() * ww, alea() * hh, 2, 2); } c.strokeStyle = '#d8b13a'; c.lineWidth = 6; c.strokeRect(10, 0, ww - 20, hh + 20); c.lineWidth = 2; c.strokeRect(24, -10, ww - 48, hh + 40); });
    const tp = new THREE.Mesh(new THREE.PlaneGeometry(CORR * 2 - 0.5, cl), new THREE.MeshStandardMaterial({ map: rep(tx, 1, cl / 6), roughness: 1 })); tp.rotation.x = -Math.PI / 2; tp.position.set(0, 0.02, (zi + zf) / 2); tp.receiveShadow = true; cena.add(tp);
    for (let j = 0; j < porLado; j++) {
      const zz = zRow(j) + PZ / 2 - 0.1 + 0.0;
      if (j < porLado - 1 || true) { for (const sx of [-1.45, 1.45]) { const lp = grupo(sx, zRow(j) + PZ / 2, 0, 0, cena); cil(0.1, 0.12, 0.03, PRETO, 0, 0, 0, lp, 12); cil(0.012, 0.012, 1.45, mat('#d8b13a', 0.3, 0.9), 0, 0.03, 0, lp, 6); const cn = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.26, 14, 1, true), emissivo('#ffd9a0', 1.2)); cn.material.side = THREE.DoubleSide; cn.position.y = 1.55; lp.add(cn); } }
      const pc = new THREE.PointLight(0xffc68a, 9, 7, 2); pc.position.set(0, 2.2, zRow(j) + PZ / 2); pc.userData.k = 9; cena.add(pc); luzesPonto.push(pc); pool(0, zRow(j) + PZ / 2, 3.2, '#ffb867', 0.14);
    }
    const pc0 = new THREE.PointLight(0xffc68a, 9, 7, 2); pc0.position.set(0, 2.2, zRow(0) - PZ / 2 + 0.3); pc0.userData.k = 9; cena.add(pc0); luzesPonto.push(pc0);
    monstera(cena, -1.5, zi + 0.7, 1.2, 0, VASO_ESC); monstera(cena, 1.5, zi + 0.7, 1.2); monstera(cena, -1.5, zf - 0.2, 1.1); monstera(cena, 1.5, zf - 0.2, 1.1, 0, VASO_ESC);
    plano(3.0, 0.5, basico(texTexto('AGÊNCIA IA DREAM', 'EQUIPE DE IA · SEMPRE LIGADA', '#ffb867', '#1d140f', 1024, 170)), 0, 0.26, zf + 0.35, 0, cena);
  }
  // ---------- SALA DO GERENTE (maior, premium) ----------
  const palG = PALETA_GERENTE;
  let G_seat = null;
  const G = construirGerente();
  function construirGerente() {
    const cx = GX, cz = GZ, w = GW, d = GD, H = 3.1, pal = palG;
    const g = grupo(cx, cz, 0, 0, cena);
    const NOGUEIRA = madMat('#6b4026', 0.45), NOG_ESC = madMat('#3c2314', 0.5), OURO = mat('#d8b13a', 0.3, 0.9), PAR = mat('#3b2d27', 0.9), PAR_ESC = mat('#241a16', 0.9), CREME = mat('#e8dcc4', 0.8);
    const x0 = -w / 2, z0 = -d / 2;
    caixa(w, 0.3, d, new THREE.MeshStandardMaterial({ color: '#33200f', map: GRAO, roughness: 0.55 }), 0, -0.31, 0, g);
    const piso = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.12, d - 0.12), new THREE.MeshStandardMaterial({ map: rep(PISOTEX, (w - 0.12) / 1.5, (d - 0.12) / 1.5), color: '#7a5238', roughness: 0.4, metalness: 0.08 })); piso.rotation.x = -Math.PI / 2; piso.position.y = 0.005; piso.receiveShadow = true; g.add(piso);
    caixa(w + 0.04, 0.05, 0.07, OURO, 0, -0.045, d / 2 + 0.01, g, false); caixa(0.07, 0.05, d + 0.04, OURO, w / 2 + 0.01, -0.045, 0, g, false);
    plano(w * 0.5, 0.22, basico(texTexto('GERÊNCIA · SEGUNDO CÉREBRO', '', '#ffc86b', '#1d140f', 1536, 128)), 0, -0.16, d / 2 + 0.002, 0, g);
    const tam = (o) => { o.userData.dinamico = true; return o; };
    const parN = tam(grupo(0, z0, 0, 0, g)), parO = tam(grupo(x0, 0, 0, 0, g)), parL = tam(grupo(w / 2, 0, 0, 0, g));
    caixa(w + 0.12, H, 0.12, PAR, 0, 0, 0, parN); caixa(w + 0.16, 0.05, 0.16, CREME, 0, H, 0, parN, false);
    caixa(0.12, H, d, PAR, 0, 0, 0, parO); caixa(0.16, 0.05, d + 0.16, CREME, 0, H, 0, parO, false);
    caixa(0.12, H, d, PAR, 0, 0, 0, parL); caixa(0.16, 0.05, d + 0.16, CREME, 0, H, 0, parL, false);
    caixa(0.2, H + 0.05, 0.2, CREME, x0, 0, z0, g, false); caixa(0.2, H + 0.05, 0.2, CREME, w / 2, 0, z0, g, false);
    // parede de ripas de nogueira ao redor da TV
    const rx0 = -3.0, rx1 = 3.0;
    { const n = Math.floor((rx1 - rx0) / 0.14); caixa(rx1 - rx0, H - 0.1, 0.03, PAR_ESC, 0, 0.05, z0 + 0.075, g, false);
      for (let i = 0; i < n; i++) caixa(0.09, H - 0.1, 0.05, NOGUEIRA, rx0 + 0.07 + i * 0.14, 0.05, z0 + 0.1, g, false);
      for (const sx of [rx0, rx1]) caixa(0.07, H - 0.1, 0.1, NOG_ESC, sx, 0.05, z0 + 0.1, g, false);
      caixa(rx1 - rx0, 0.03, 0.02, emissivo('#ffb867', 1.8), 0, 0.07, z0 + 0.13, g, false); caixa(rx1 - rx0, 0.03, 0.02, emissivo('#ffb867', 1.8), 0, H - 0.2, z0 + 0.13, g, false); }
    // TV GRANDE do Segundo Cérebro (parede norte, virada para o sul)
    const TW = 3.4, TH = TW * 9 / 16, TY = 1.85;
    const canvas = document.createElement('canvas'); canvas.width = 1280; canvas.height = 720;
    const textura = new THREE.CanvasTexture(canvas); textura.colorSpace = THREE.SRGBColorSpace; textura.anisotropy = 8;
    caixa(TW + 0.14, TH + 0.14, 0.08, PRETO, 0, TY - (TH + 0.14) / 2, z0 + 0.19, g, false);
    plano(TW, TH, basico(textura), 0, TY, z0 + 0.235, 0, g);
    caixa(TW + 0.2, 0.03, 0.1, emissivo('#a78bfa', 1.4), 0, TY + TH / 2 + 0.09, z0 + 0.19, g, false); caixa(TW + 0.2, 0.03, 0.1, emissivo('#ffb867', 1.2), 0, TY - TH / 2 - 0.12, z0 + 0.19, g, false);
    // PAINEL da Fábrica de Testes, à direita da TV (lê fabrica-placar.json em fabrica-tv.js)
    const PW = 1.06, PH = PW * 16 / 9, PX = 2.42;
    const canvasFabrica = document.createElement('canvas'); canvasFabrica.width = 540; canvasFabrica.height = 960;
    const texturaFabrica = new THREE.CanvasTexture(canvasFabrica); texturaFabrica.colorSpace = THREE.SRGBColorSpace; texturaFabrica.anisotropy = 8;
    caixa(PW + 0.1, PH + 0.1, 0.08, PRETO, PX, TY - (PH + 0.1) / 2, z0 + 0.19, g, false);
    plano(PW, PH, basico(texturaFabrica), PX, TY, z0 + 0.235, 0, g);
    caixa(PW + 0.14, 0.03, 0.1, emissivo('#34d399', 1.4), PX, TY + PH / 2 + 0.07, z0 + 0.19, g, false); caixa(PW + 0.14, 0.03, 0.1, emissivo('#ffb867', 1.2), PX, TY - PH / 2 - 0.1, z0 + 0.19, g, false);
    // aparador baixo sob a TV
    caixaR(3.6, 0.55, 0.5, NOG_ESC, 0, 0.0, z0 + 0.4, g, 0.02); for (let i = 0; i < 3; i++) caixa(0.5, 0.012, 0.012, OURO, -1.1 + i * 1.1, 0.35, z0 + 0.66, g, false);
    colisor(cx, cz + z0 + 0.4, 3.6, 0.5);
    // objetos no aparador: globo, troféu, livros, planta
    { const gb = grupo(-1.3, z0 + 0.4, 0, 0.55, g); cil(0.1, 0.1, 0.03, PRETO, 0, 0, 0, gb, 12); cil(0.012, 0.012, 0.14, OURO, 0, 0.03, 0, gb, 6); const es = esf(0.15, mat('#2b6aa8', 0.5), 0, 0.3, 0, gb); const co = new THREE.Mesh(new THREE.IcosahedronGeometry(0.152, 1), mat('#58a36c', 0.8)); co.scale.set(0.92, 0.5, 0.92); co.position.set(0, 0.32, 0); gb.add(co); es.userData.fixo = co.userData.fixo = true; animados.push((t) => { es.rotation.y = t * 0.3; co.rotation.y = t * 0.3; }); }
    { const tr = grupo(1.3, z0 + 0.4, 0, 0.55, g); cil(0.07, 0.07, 0.03, PRETO, 0, 0, 0, tr, 10); cil(0.02, 0.02, 0.18, OURO, 0, 0.03, 0, tr, 6); cil(0.1, 0.04, 0.18, OURO, 0, 0.21, 0, tr, 12); }
    livros(g, 0.7, 0.55, z0 + 0.4, 5); sansevieria(g, -0.6, z0 + 0.4, 0.9, 0.55);
    // plantas altas ladeando a TV
    monstera(g, -3.4, z0 + 0.45, 1.5); monstera(g, 3.4, z0 + 0.45, 1.5, 0, VASO_ESC);
    // quadros e prateleiras nas laterais da parede norte
    prateleira(g, -4.6, 1.9, z0 + 0.15, 1.8, NOGUEIRA, '#ffb867'); monstera(g, -4.2, z0 + 0.17, 0.6, 1.94); livros(g, -5.0, 1.935, z0 + 0.15, 5);
    prateleira(g, 4.6, 1.9, z0 + 0.15, 1.8, NOGUEIRA, '#ffb867'); sansevieria(g, 4.3, z0 + 0.15, 0.8, 1.94); livros(g, 4.8, 1.935, z0 + 0.15, 4);
    quadro(g, -5.0, 1.55, z0 + 0.075, 0.38, 0.5, texPoster('sol', '#ffb867')); quadro(g, 5.0, 1.55, z0 + 0.075, 0.38, 0.5, texPoster('tipo', '#ffb867'));
    relogio(g, 0, 2.95, z0 + 0.12, 0, NOGUEIRA);
    // janela grande na parede oeste + estante alta
    { const jg = grupo(x0 + 0.062, -1.2, Math.PI / 2, 0.55, g); caixa(2.6, 1.9, 0.04, CREME, 0, -0.1, -0.005, jg, false); plano(2.4, 1.7, basico(texJanela('#ffb867')), 0, 0.85 - 0.1 + 0.1, 0.02, 0, jg); caixa(0.05, 1.7, 0.05, CREME, 0, 0, 0.03, jg, false); caixa(2.4, 0.05, 0.05, CREME, 0, 0.8, 0.03, jg, false); }
    for (let i = 0; i < 2; i++) { const e = grupo(x0 + 0.3, 1.0 + i * 1.3, Math.PI / 2, 0, g); caixa(1.2, 2.2, 0.34, NOG_ESC, 0, 0, 0, e); for (let k = 1; k < 5; k++) { caixa(1.12, 0.03, 0.3, NOGUEIRA, 0, k * 0.43, 0.02, e, false); } for (let k = 0; k < 4; k++) for (let b = 0; b < 8; b++) caixa(0.05, 0.28, 0.2, mat(['#9a2c2c', '#2d5a7a', '#c9a33a', '#3f7a5a', '#6b4a8a', '#d8d0c0'][(b + k) % 6], 0.8), -0.5 + b * 0.13 + (k % 2) * 0.02, 0.05 + k * 0.43, 0.02, e, false); colisor(cx + x0 + 0.3, cz + 1.0 + i * 1.3, 0.4, 1.2); }
    // tapete grande escuro com borda dourada + mesa executiva (o gerente senta de frente para a TV)
    { const tp = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 3.6), new THREE.MeshStandardMaterial({ map: canvasTex(256, 192, (c, ww, hh) => { c.fillStyle = '#2a2628'; c.fillRect(0, 0, ww, hh); for (let i = 0; i < 2500; i++) { const v = alea(); c.fillStyle = v > 0.5 ? `rgba(255,255,255,${(v - 0.5) * 0.12})` : `rgba(0,0,0,${(0.5 - v) * 0.3})`; c.fillRect(alea() * ww, alea() * hh, 2, 2); } c.strokeStyle = '#c9a24a'; c.lineWidth = 5; c.strokeRect(8, 8, ww - 16, hh - 16); c.lineWidth = 2; c.strokeRect(18, 18, ww - 36, hh - 36); }), roughness: 1 })); tp.rotation.x = -Math.PI / 2; tp.position.set(0, 0.02, 1.0); tp.receiveShadow = true; g.add(tp); }
    const DZ = 0.9, DX = 0; // centro do tampo
    caixaR(2.6, 0.06, 1.05, NOGUEIRA, DX, 0.74, DZ, g, 0.015); caixa(2.6, 0.015, 1.05, emissivo('#ffb867', 0.5), DX, 0.74, DZ, g, false).visible = false;
    for (const sx of [-1, 1]) caixaR(0.08, 0.74, 0.95, NOG_ESC, DX + sx * 1.2, 0, DZ, g, 0.01);
    caixa(2.3, 0.4, 0.04, NOG_ESC, DX, 0.34, DZ - 0.45, g, false); caixa(2.6, 0.02, 0.02, OURO, DX, 0.74, DZ + 0.53, g, false);
    colisor(cx + DX, cz + DZ, 2.6, 1.05);
    // itens da mesa: notebook, tablet, abajur, plaquinha, caneta, mapa
    { const m = grupo(DX, DZ, 0, 0.8, g); // topo da mesa em y 0.8
      caixa(0.36, 0.015, 0.25, METAL, -0.5, 0, 0.1, m); const lt = caixa(0.36, 0.24, 0.012, PRETO, -0.5, 0.012, -0.03, m); lt.rotation.x = -0.2; plano(0.33, 0.21, basico(texTela('brain', '#ffb867', 256, 160)), -0.5, 0.14, -0.022, 0, m).rotation.x = -0.2;
      caixa(0.3, 0.01, 0.22, mat('#0e0e11', 0.7), 0.3, 0, 0.18, m, false); caixa(0.55, 0.004, 0.4, mat('#e9e2d2', 0.9), 0.55, 0, -0.1, m, false);
      const ab = grupo(0.95, -0.2, 0, 0, m); cil(0.1, 0.12, 0.03, OURO, 0, 0, 0, ab, 14); cil(0.012, 0.012, 0.36, OURO, 0, 0.03, 0, ab, 6); const cn = new THREE.Mesh(new THREE.ConeGeometry(0.14, 0.16, 14, 1, true), emissivo('#ffd9a0', 1.3)); cn.material.side = THREE.DoubleSide; cn.position.y = 0.42; ab.add(cn);
      caixa(0.28, 0.06, 0.05, OURO, 0.05, 0, -0.35, m); plano(0.26, 0.05, basico(texTexto('GERENTE-GERAL', '', '#222', '#d8b13a', 512, 96)), 0.05, 0.035, -0.322, 0, m).rotation.x = -0.2;
      caneca(m, -0.9, 0, 0.0, '#e8e2d6'); }
    // cadeira de couro alta (o gerente senta aqui, de frente para a TV = norte)
    { const sx = DX, sz = DZ + 1.05; const c = grupo(sx, sz, ROT_CADEIRA, 0, g);
      for (let i = 0; i < 5; i++) { const a = i * 1.2566; const sp = caixa(0.34, 0.025, 0.04, GRAFITE, Math.cos(a) * 0.17, 0.08, Math.sin(a) * 0.17, c, false); sp.rotation.y = -a; esf(0.03, GRAFITE, Math.cos(a) * 0.34, 0.04, Math.sin(a) * 0.34, c); }
      cil(0.04, 0.04, 0.3, METAL, 0, 0.1, 0, c, 8); caixaR(0.56, 0.11, 0.54, mat('#2a1810', 0.5), 0, 0.4, 0, c, 0.05); caixaR(0.56, 0.95, 0.12, mat('#2a1810', 0.5), 0, 0.5, -0.3, c, 0.06).rotation.x = -0.12;
      for (const s of [-1, 1]) caixaR(0.08, 0.05, 0.4, mat('#2a1810', 0.5), s * 0.32, 0.68, -0.02, c, 0.02); caixa(0.4, 0.04, 0.05, emissivo('#ffb867', 0.9), 0, 1.2, -0.25, c, false); G_seat = { x: cx + sx, z: cz + sz }; }
    // sofá e poltronas à direita, mesa de centro
    { const sf = grupo(3.6, 2.2, Math.PI / 2 * 0, 0, g); // sofá virado para o norte (TV)
      caixaR(2.4, 0.4, 0.95, mat('#3a2a22', 0.8), 0, 0.12, 0, sf, 0.1); caixaR(2.4, 0.55, 0.22, mat('#3a2a22', 0.8), 0, 0.45, 0.4, sf, 0.1); for (const s of [-1, 1]) caixaR(0.2, 0.5, 0.95, mat('#3a2a22', 0.8), s * 1.1, 0.12, 0, sf, 0.08);
      for (let i = 0; i < 3; i++) caixaR(0.7, 0.14, 0.78, mat('#4a362b', 0.85), -0.8 + i * 0.8, 0.5, -0.06, sf, 0.06);
      caixaR(0.4, 0.4, 0.12, mat('#c9a24a', 0.8), -0.9, 0.58, 0.2, sf, 0.05).rotation.z = 0.2; caixaR(0.4, 0.4, 0.12, mat('#7a3a2a', 0.8), 0.9, 0.58, 0.2, sf, 0.05).rotation.z = -0.2;
      colisor(cx + 3.6, cz + 2.2, 2.4, 0.95); }
    { const mc = grupo(3.6, 0.7, 0, 0, g); caixaR(1.3, 0.05, 0.7, NOGUEIRA, 0, 0.4, 0, mc, 0.02); for (const sx of [-1, 1]) for (const sz of [-1, 1]) caixa(0.04, 0.4, 0.04, OURO, sx * 0.58, 0, sz * 0.28, mc, false); livros(mc, -0.2, 0.45, 0.0, 3, 0.3); sansevieria(mc, 0.3, 0.0, 0.45, 0.45); colisor(cx + 3.6, cz + 0.7, 1.3, 0.7); }
    { const pl = grupo(-3.9, 1.5, Math.PI / 2 * 1.0 + 0.4, 0, g); caixaR(0.85, 0.4, 0.8, mat('#6b2a2a', 0.8), 0, 0.1, 0, pl, 0.1); caixaR(0.85, 0.55, 0.2, mat('#6b2a2a', 0.8), 0, 0.4, -0.33, pl, 0.1); colisor(cx - 3.9, cz + 1.5, 0.9, 0.9); }
    // plantas, abajur de piso, ar
    monstera(g, -5.3, 2.8, 1.3); monstera(g, 5.3, 2.8, 1.2, 0, VASO_ESC); sansevieria(g, -2.4, 0.3, 1.1); sansevieria(g, 5.4, -0.9, 1.2);
    { const lp = grupo(2.2, 3.1, 0, 0, g); cil(0.12, 0.14, 0.03, PRETO, 0, 0, 0, lp, 12); cil(0.012, 0.012, 1.45, OURO, 0, 0.03, 0, lp, 6); const cn = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.3, 16, 1, true), emissivo('#ffd9a0', 1.1)); cn.material.side = THREE.DoubleSide; cn.position.y = 1.55; lp.add(cn); }
    // luzes
    const pt = new THREE.PointLight(0xffc68a, 16, 12, 2); pt.position.set(cx, 2.4, cz + 0.8); pt.userData.k = 16; cena.add(pt); luzesPonto.push(pt);
    const pt2 = new THREE.PointLight(0xffb060, 10, 9, 2); pt2.position.set(cx + 3.6, 2.2, cz + 1.2); pt2.userData.k = 10; cena.add(pt2); luzesPonto.push(pt2);
    const pt3 = new THREE.PointLight(0xb9a0ff, 8, 8, 2); pt3.position.set(cx, 2.0, cz + z0 + 1.0); pt3.userData.k = 8; cena.add(pt3); luzesPonto.push(pt3);
    pool(cx, cz + 1.2, 4.5, '#ffb867', 0.1);
    paredes.push({ g: parN, cx, cz: cz + z0, nx: 0, nz: 1, escala: 1 }, { g: parO, cx: cx + x0, cz, nx: 1, nz: 0, escala: 1 }, { g: parL, cx: cx + w / 2, cz, nx: -1, nz: 0, escala: 1 });
    colisor(cx, cz + z0, w + 0.12, 0.14); colisor(cx + x0, cz, 0.14, d); colisor(cx + w / 2, cz, 0.14, d);
    return { telaCerebro: { canvas, textura }, telaFabrica: { canvas: canvasFabrica, textura: texturaFabrica } };
  }
  const telaCerebro = G.telaCerebro;
  const telaFabrica = G.telaFabrica;
  {
    // caminho do gerente: mesa → lado → frente da sala → portal entre as salas 4 e 5 (x=0) → calçada
    const gx = GX, gz = GZ;
    SALAS[gerente.slug] = { nome: 'Sala do Gerente-Geral', x0: gx - GW / 2, x1: gx + GW / 2, z0: gz - GD / 2, z1: gz + GD / 2 };
    no('gM', gx + 1.8, gz + 0.9); no('gF', 0, gz + GD / 2 + 0.5); lig('gM', 'gF'); lig('gF', 'C0');
    no('gSofa', gx + 3.6, gz + 3.0); lig('gM', 'gSofa'); no('gJan', gx - 3.4, gz - 0.6); lig('gM', 'gJan'); no('gEst', gx - 4.9, gz + 1.7); lig('gJan', 'gEst'); no('gTV', gx + 0.0, gz + 2.7); lig('gM', 'gTV');
    salas[gerente.slug] = { zona: 'gerencia', baia: 'Sala do Gerente', gerente: true, assento: { x: G_seat.x, z: G_seat.z, rot: ROT_CADEIRA, y: 0.51 }, lado: { x: gx + 1.8, z: gz + 0.9 }, no: N.gM };
    pois.push({ x: gx + 3.6, z: gz + 3.2, rot: Math.PI, sentar: true, nome: 'sofá', no: N.gSofa }, { x: gx - 3.0, z: gz - 0.6, rot: -Math.PI / 2, nome: 'janela', no: N.gJan }, { x: gx - 4.2, z: gz + 1.7, rot: -Math.PI / 2, nome: 'estante', no: N.gEst }, { x: gx + 0.0, z: gz + 2.7, rot: Math.PI, nome: 'TV do Cérebro', no: N.gTV });
  }
  // BFS simples para os passeios
  function caminho(a, b) { if (a === b) return [nos[a]]; const ant = new Map([[a, -1]]); const fila = [a]; while (fila.length) { const u = fila.shift(); if (u === b) break; for (const v of viz[u]) if (!ant.has(v)) { ant.set(v, u); fila.push(v); } } if (!ant.has(b)) return [nos[a], nos[b]]; const out = []; for (let u = b; u !== -1; u = ant.get(u)) out.push(nos[u]); return out.reverse(); }
  const noMaisPerto = (x, z) => { let bi = 0, bd = 1e9; nos.forEach((n, i) => { const d = Math.hypot(n.x - x, n.z - z); if (d < bd) { bd = d; bi = i; } }); return bi; };
  function rota(x, z, noOrigem, noDestino, destino) {
    const de = noOrigem == null ? noMaisPerto(x, z) : noOrigem;
    const pts = caminho(de, noDestino).map((q) => ({ x: q.x, z: q.z }));
    if (destino && destino.via) pts.push(...destino.via);
    if (destino) pts.push({ x: destino.x, z: destino.z });
    return pts;
  }

  // ---------- luzes e dia/noite ----------
  function definirNoite(noite) {
    cena.background.copy(noite ? ceuNoite : ceuDia); cena.fog.color.copy(noite ? ceuNoite : ceuDia);
    baseM.color.set(noite ? '#211a28' : '#e0a870');
    hemi.intensity = noite ? 1.6 : 1.5; hemi.color.set(noite ? 0xcdb28e : 0xffe6c6);
    sol.intensity = noite ? 1.35 : 2.2; sol.color.set(noite ? 0xffdcb0 : 0xfff0dc);
    // cor pronta do chão de longe = o que o material com luz daria ali (difuso de Lambert: cor/π × (céu + sol·cosθ))
    { const L = new THREE.Vector3().subVectors(sol.position, sol.target.position).normalize(), nl = Math.max(0, L.y);
      const irr = new THREE.Color().copy(hemi.color).multiplyScalar(hemi.intensity).add(new THREE.Color().copy(sol.color).multiplyScalar(sol.intensity * nl));
      const aj = AJUSTE_CHAO[noite ? 'noite' : 'dia'];
      baseLongeM.color.copy(baseM.color).multiply(irr).multiplyScalar(1 / Math.PI); baseLongeM.color.setRGB(baseLongeM.color.r * aj[0], baseLongeM.color.g * aj[1], baseLongeM.color.b * aj[2]); }
    for (const m of neon) { if (m.userData._k == null) m.userData._k = m.emissiveIntensity; m.emissiveIntensity = noite ? m.userData._k : m.userData._k * 0.55; }
    for (const l of luzesPonto) l.intensity = noite ? l.userData.k : l.userData.k * 0.45;
    for (const p of pools) p.material.opacity = noite ? p.userData.op : p.userData.op * 0.3;
  }
  definirNoite(true);

  // ---------- desempenho: funde as peças fixas com o mesmo material ----------
  // "Deixar mais leve" (20/11/2026): antes eram ~1.300 chamadas de desenho por quadro, porque (1) cada peça criava o
  // próprio material (655 materiais, quase todos repetidos: mesma cor/aspereza/textura) e (2) as peças presas nas
  // paredes que abaixam (grupos "dinamico": ripas, prateleiras, quadros…) ficavam de fora da fusão (~840 peças).
  // Agora: materiais IGUAIS viram um só (visual idêntico) e as peças de cada parede são fundidas DENTRO do grupo da
  // parede (ela continua abaixando inteira). Animados (userData.fixo), transparentes e dupla face continuam soltos.
  function fundirEstaticos() {
    cena.updateMatrixWorld(true);
    const dinamicos = new Set(); cena.traverse((o) => { if (o.userData.dinamico) dinamicos.add(o); });
    const fundivel = (o) => o.isMesh && !o.isInstancedMesh && !o.isSkinnedMesh && !o.userData.fixo && !Array.isArray(o.material) && !o.material.transparent && o.material.blending !== THREE.AdditiveBlending && o.material.side !== THREE.DoubleSide;
    // 1) materiais iguais → um só (o que muda em tempo de execução — chão de fora, neon do dia/noite — fica no próprio grupo)
    const protegidos = new Set([baseM, baseLongeM]), emNeon = new Set(neon);
    const tex = (t) => (t ? t.uuid : '');
    const assinatura = (m) => [m.type, m.color && m.color.getHex(), m.emissive && m.emissive.getHex(), m.emissiveIntensity, m.roughness, m.metalness, tex(m.map), tex(m.normalMap), tex(m.roughnessMap), tex(m.metalnessMap), tex(m.emissiveMap), tex(m.aoMap), tex(m.alphaMap), tex(m.envMap), m.side, m.opacity, m.toneMapped, m.vertexColors, m.flatShading, m.fog, m.depthWrite, m.depthTest, m.colorWrite, m.alphaTest, m.wireframe, m.polygonOffset, emNeon.has(m)].join('|');
    const canonico = new Map(), troca = new Map();
    cena.traverse((o) => {
      if (!fundivel(o) || protegidos.has(o.material) || troca.has(o.material)) return;
      const k = assinatura(o.material);
      if (!canonico.has(k)) canonico.set(k, o.material);
      troca.set(o.material, canonico.get(k));
    });
    // geometria da peça no espaço de "ref" (a cena ou o grupo da parede), só com posição/normal/uv
    const _inv = new THREE.Matrix4(), _m = new THREE.Matrix4();
    function prepGeo(o, ref) {
      let g = o.geometry.clone(); if (g.index) g = g.toNonIndexed();
      _m.copy(o.matrixWorld); if (ref !== cena) _m.premultiply(_inv.copy(ref.matrixWorld).invert());
      g.applyMatrix4(_m);
      if (_m.determinant() < 0) for (const nome of ['position', 'normal', 'uv']) { const at = g.attributes[nome]; if (!at) continue; const n = at.itemSize; for (let i = 0; i + 2 < at.count; i += 3) for (let k = 0; k < n; k++) { const a1 = at.array[(i + 1) * n + k]; at.array[(i + 1) * n + k] = at.array[(i + 2) * n + k]; at.array[(i + 2) * n + k] = a1; } }   // espelhado: desvira os triângulos
      for (const nome of Object.keys(g.attributes)) if (!['position', 'normal', 'uv'].includes(nome)) g.deleteAttribute(nome);
      if (!g.attributes.uv) g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2));
      return g;
    }
    // 2) junta por (material, sombra) dentro de cada "dono": a cena (peças fixas) ou o grupo de cada parede.
    //    Materiais que só diferem na COR também se juntam: a cor de cada peça vai para os vértices (vertexColors),
    //    com o material em branco — a conta de cor é a mesma (cor × textura × luz), então o pixel não muda.
    const donoDe = (o) => { let dono = cena; for (let p = o.parent; p && p !== cena; p = p.parent) if (dinamicos.has(p)) { if (dono !== cena) return null; dono = p; } return dono; };
    const semCor = (m) => !protegidos.has(m) && !emNeon.has(m) && !m.vertexColors && m.color && ['MeshStandardMaterial', 'MeshBasicMaterial', 'MeshLambertMaterial', 'MeshPhongMaterial'].includes(m.type);
    const classe = (m) => (semCor(m) ? 'cls:' + assinatura(m).split('|').filter((_, i) => i !== 1).join('|') : 'mat:' + m.uuid);   // posição 1 da assinatura = cor
    const porChave = new Map(), antigos = [];
    cena.traverse((o) => {
      if (!fundivel(o)) return;
      const dono = donoDe(o); if (!dono) return;                      // parede dentro de parede: deixa como está
      const material = troca.get(o.material) || o.material;
      const chave = `${dono.uuid}|${classe(material)}|${o.castShadow ? 'c' : 'n'}${dono !== cena && o.receiveShadow ? 'r' : ''}`;
      if (!porChave.has(chave)) porChave.set(chave, { dono, cast: o.castShadow, receive: o.receiveShadow, pecas: [] });
      porChave.get(chave).pecas.push({ g: prepGeo(o, dono), material }); antigos.push(o);
    });
    for (const o of antigos) { o.parent.remove(o); o.geometry.dispose(); }
    for (const { dono, cast, receive, pecas } of porChave.values()) {
      const mats = [...new Set(pecas.map((x) => x.material))];
      let material = mats[0];
      if (mats.length > 1) {                                          // várias cores: cor nos vértices + material branco
        material = mats[0].clone(); material.color.setRGB(1, 1, 1); material.vertexColors = true;
        for (const { g, material: m } of pecas) { const n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { a[i * 3] = m.color.r; a[i * 3 + 1] = m.color.g; a[i * 3 + 2] = m.color.b; } g.setAttribute('color', new THREE.BufferAttribute(a, 3)); }
      }
      const geos = pecas.map((x) => x.g);
      const me = new THREE.Mesh(mergeGeometries(geos, false), material);
      me.castShadow = cast; me.receiveShadow = dono === cena ? true : receive; me.matrixAutoUpdate = false; dono.add(me); geos.forEach((g) => g.dispose());
    }
    // o que ficou solto também usa o material único (menos trocas de estado na placa de vídeo)
    cena.traverse((o) => { if (o.isMesh && !Array.isArray(o.material) && troca.has(o.material)) o.material = troca.get(o.material); });
  }
  fundirEstaticos();

  // ---------- zonas (câmera) ----------
  const zonas = { geral: { nome: 'Visão Geral', alvo: [0, 0, (GZ - GD / 2 + ZFIM) / 2], dist: 50, orbita: true } };
  zonas.gerencia = { nome: 'Gerente', alvo: [GX, 0.6, GZ + 0.4], dist: 13 };
  for (const { slug, cx, cz } of infoSalas) { const ag = equipe.find((e) => e.slug === slug); zonas[`sala-${slug}`] = { nome: ag?.nome || slug, alvo: [cx, 0.8, cz], dist: 7.5 }; }
  const ordemZonas = ['geral', 'gerencia', ...infoSalas.map((s) => `sala-${s.slug}`)];
  for (const [k, z] of Object.entries(zonas)) { if (!SALAS[k]) SALAS[k] = { nome: z.nome }; }

  // ---------- por quadro: paredes que abaixam quando a câmera passa por trás + telas vivas ----------
  let acumTela = 0;
  function atualizar(camera, dt, t, pessoas = []) {
    const k = Math.min(1, dt * 7);
    let mexeuParede = false;   // devolvido ao escritório: com sombra fixa, a sombra só é refeita quando uma parede mexe
    for (const p of paredes) {
      const por_tras = ((camera.position.x - p.cx) * p.nx + (camera.position.z - p.cz) * p.nz) < -0.2;   // câmera do lado de fora da parede
      const alvo = por_tras ? 0.14 : 1;
      if (p.escala === alvo) continue;
      p.escala += (alvo - p.escala) * k;
      if (Math.abs(alvo - p.escala) < 0.003) p.escala = alvo;          // chega e para (não fica mexendo para sempre)
      p.g.scale.y = p.escala; mexeuParede = true;
    }
    acumTela += dt;
    if (acumTela > 0.12) { acumTela = 0;
      for (const tv of telasVivas) { const novo = texTela(tv.tipo, tv.cor, tv.w, tv.h, t); const c = tv.tex.image; const ctx = c.getContext('2d'); ctx.drawImage(novo.image, 0, 0); tv.tex.needsUpdate = true; novo.dispose(); } }
    for (const f of animados) f(t);
    return mexeuParede;
  }

  const limites = { x0: FX0, x1: FX1, z0: GZ - GD / 2 - 1.2, z1: ZFIM };
  const inicioGerente = [{ x: GX - 1.6, z: GZ + 2.6, rot: 0 }, { x: GX - 1.6, z: GZ + 3.3, rot: 0 }, { x: GX, z: GZ + GD / 2 + 0.6, rot: 0 }];
  return { cena, colisores, salas, pois, zonas, rota, atualizar, definirNoite, telaCerebro, telaFabrica, limites, centro: new THREE.Vector3(0, 0, 4), portas: [], grafo: { nos, viz, N }, ordemZonas, inicioGerente, dir: [0.22, 0.95, 0.55], fileira, paletas: PALETAS };
}
