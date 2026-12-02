#!/usr/bin/env node
// Avisa o CEO que um vídeo ficou pronto para aprovação.
// Uso: node ferramentas/video-pronto.mjs "<caminho do vídeo>" "<cliente>" "<horário/tipo>" "<descrição curta>"
// Ex.: node ferramentas/video-pronto.mjs "/.../final.mp4" "eduardo-schroeder" "08h30-carro" "Planos e o inimigo"
//
// O que faz:
// 1. COPIA o vídeo (nunca move) para VIDEOS-PRONTOS/AAAA-MM-DD/<cliente>_<horario>_<descricao>.mp4
// 2. Acrescenta uma linha em VIDEOS-PRONTOS/AAAA-MM-DD/PARA-APROVAR.md
// 3. Mostra uma notificação no macOS
// 4. Registra o evento no feed do escritório 3D (escritorio/eventos.jsonl)
// 0. Topaz SÓ QUANDO O CEO PEDIR (decisão do CEO, 23/11/2026: em alguns tipos de vídeo a imagem fica estranha).
//    Padrão: entrega o render original e cria "<vídeo>-leve.mp4" (prévia para o celular do CEO).
//    Com --com-topaz: roda ferramentas/topaz-melhorar.sh (Focus Fix Standard, compressão 100%, detalhe 100%,
//    nitidez 70%, ruído 70%), cria "<vídeo>_topaz.mp4" e "<vídeo>_topaz-leve.mp4", e o que vai para aprovação
//    é a versão melhorada. --sem-topaz continua aceito e não muda nada.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const comTopaz = args.includes('--com-topaz');
let [origem, cliente = 'sem-cliente', horario = 'video', descricao = ''] = args.filter((a) => a !== '--sem-topaz' && a !== '--com-topaz');
if (!origem || !fs.existsSync(origem)) {
  console.error('Vídeo não encontrado: ' + origem);
  process.exit(1);
}

const TOPAZ_APP = '/Applications/Topaz Video AI.app/Contents/MacOS/ffmpeg';
if (comTopaz && !fs.existsSync(TOPAZ_APP)) {
  console.error('Topaz pedido, mas o app não foi encontrado. Sigo com o render original.');
} else if (comTopaz && !/_topaz(-leve)?\.[^.]+$/.test(origem)) {
  const melhorado = origem.replace(/\.[^.]+$/, '') + '_topaz.mp4';
  try {
    console.log('Topaz: melhorando a qualidade (pode levar ~3 min por minuto de vídeo)...');
    execFileSync('bash', [path.join(RAIZ, 'ferramentas', 'topaz-melhorar.sh'), origem], { stdio: 'inherit' });
    if (fs.existsSync(melhorado)) {
      origem = melhorado;
      descricao = descricao ? descricao + ' (Topaz)' : 'Topaz';
      console.log('Topaz OK: ' + melhorado);
    }
  } catch (e) {
    console.error('Topaz falhou, sigo com o render original: ' + e.message);
  }
}

// Prévia leve (< 9,5 MB) para o celular do CEO quando o Topaz não rodou. Nunca é a versão de postar.
if (!/_topaz\.[^.]+$/.test(origem) && !/-leve\.[^.]+$/.test(origem)) {
  const leve = origem.replace(/\.[^.]+$/, '') + '-leve.mp4';
  // 29/11/2026: refaz a leve quando o vídeo foi renderizado de novo (antes ela só nascia uma vez e o CEO recebia a
  // prévia ANTIGA de um vídeo já corrigido)
  if (!fs.existsSync(leve) || fs.statSync(leve).mtimeMs < fs.statSync(origem).mtimeMs) {
    try {
      const dur = parseFloat(execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', origem]).toString());
      const vb = Math.max(600, Math.floor((7.8 * 8 * 1024) / dur - 128));
      execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', origem, '-vf', 'scale=720:-2', '-c:v', 'h264_videotoolbox', '-b:v', `${vb}k`, '-maxrate', `${vb}k`, '-bufsize', `${vb * 2}k`, '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', leve], { stdio: 'inherit' });
      console.log('LEVE: ' + leve);
    } catch (e) {
      console.error('Não consegui criar a prévia leve: ' + e.message);
    }
  }
}

const agora = new Date();
const dia = agora.toLocaleDateString('sv-SE'); // AAAA-MM-DD no fuso local
const hora = agora.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });
const limpa = (s) => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^\w-]+/g, '-').replace(/-+/g, '-').replace(/^-|-$/g, '').toLowerCase().slice(0, 50);

const pasta = path.join(RAIZ, 'VIDEOS-PRONTOS', dia);
fs.mkdirSync(pasta, { recursive: true });
const ext = path.extname(origem) || '.mp4';
let nome = `${limpa(cliente)}_${limpa(horario)}${descricao ? '_' + limpa(descricao) : ''}${ext}`;
if (/_topaz\.[^.]+$/.test(origem)) nome = nome.replace(new RegExp(`\\${ext}$`), `_topaz${ext}`);
let n = 2;
while (fs.existsSync(path.join(pasta, nome))) nome = nome.replace(new RegExp(`(_v\\d+)?\\${ext}$`), `_v${n++}${ext}`);
const destino = path.join(pasta, nome);
fs.copyFileSync(origem, destino);

const lista = path.join(pasta, 'PARA-APROVAR.md');
if (!fs.existsSync(lista)) {
  fs.writeFileSync(lista, `# Vídeos para aprovar — ${dia}\n\nMarque [x] quando aprovar. Nada vai ao ar sem o seu OK.\n\n| ok | hora | cliente | horário/tipo | descrição | arquivo |\n|---|---|---|---|---|---|\n`);
}
fs.appendFileSync(lista, `| [ ] | ${hora} | ${cliente} | ${horario} | ${descricao} | [${nome}](./${encodeURI(nome)}) |\n`);

try {
  const msg = `${cliente} · ${horario}${descricao ? ' · ' + descricao : ''}`.replace(/"/g, "'");
  execFileSync('osascript', ['-e', `display notification "${msg}" with title "🎬 Vídeo pronto para aprovar" sound name "Glass"`]);
} catch { /* sem notificação: segue */ }

try {
  fs.appendFileSync(path.join(RAIZ, 'escritorio', 'eventos.jsonl'),
    JSON.stringify({ t: Date.now(), ev: 'VideoPronto', agente: 'editor-de-video', desc: `${cliente} · ${horario}${descricao ? ' · ' + descricao : ''}`, arquivo: path.relative(RAIZ, destino) }) + '\n');
} catch { /* sem escritório: segue */ }

console.log(`Pronto para aprovar: ${path.relative(RAIZ, destino)}`);
