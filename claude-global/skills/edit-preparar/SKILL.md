---
name: edit-preparar
description: "Transforma o bruto em algo legível: inventário (ffprobe), HDR→SDR bt709, sincronia, transcrição com tempo por palavra (whisper-cli local), silêncios e notas de edição faladas. Use em /edit-preparar, após o edit-iniciar."
---

# edit-preparar

Prepara a mídia para as próximas etapas. Não corta nada.

- **Lê:** `briefing.md`, perfil `estilo-cortes.md`, lista de termos (Cheirin Bão, Edits, HyperFrames, nomes do cliente).
- **Escreve:** blocos `midia`, `transcricao`, `notas_edicao` no estado; `_CLAUDE/transcricao/` (por palavra, para scripts) e a transcrição por frase com pausas (é o que o Claude lê).
- **Próximo passo:** `/edit-cortes`

Se `iniciar` não estiver `concluido`, pare e sugira terminá-lo.

## Ofício (guia: `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/etapa-iniciar-preparar.md`, seção Preparar)
- **Inventário (ffprobe):** duração, fps, resolução, codec, áudio, data, **VFR** (alerta), `color_transfer`. **Vídeo HDR do iPhone: converter para SDR bt709 antes de tudo** (aprendizado: HDR estoura). Trabalhar em cópia.
- **Sincronia** de áudio/tela externa por correlação cruzada (offset + confiança); confiança baixa: avisar, não chutar.
- **Transcrição:** WAV 16 kHz mono; `whisper-cli -m "~/Library/Application Support/legendas/models/ggml-large-v3-turbo-q5_0.bin" -l pt` (ou o modelo do HyperFrames em `~/.cache/hyperframes/whisper/models/`), com tempo por palavra, mantendo hesitações; passar os termos. Procurar trechos com som e sem palavra e retranscrever **sem** o contexto inicial (o Whisper engole takes e inventa frases). O Whisper escreve "Xerimbom/Xeirinbam": corrigir para "Cheirin Bão". Frases alucinadas em silêncio ("Obrigado.") são descartadas.
- **Silêncios** > ~0,3 s mapeados (só mapear; corta a próxima etapa).
- **Notas de edição faladas** ("nota de edição … fim da nota"): início, fim (com as expressões), texto, interpretação, etapa; abertura sem fechamento termina na próxima pausa ≥ 1 s (confiança baixa). No react do Marcus, a frase de abertura ("Olha esse vídeo que viralizou aqui, ó.") é registrada como `fala_abertura` com início e fim.
- Roteiro só confere grafia; nunca troca o que foi falado.

## Scripts
| Script | O que faz | Armadilhas já tratadas |
|---|---|---|
| `/Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/scripts/preparar.py <pasta> <arquivo> [--termos "a,b"]` | inventário (ffprobe, HDR/VFR), WAV 16 kHz, whisper-cli por palavra (ms), frases com pausas, silêncios, notas de edição, `fala_abertura` no react; grava os blocos `midia`, `transcricao`, `notas_edicao` | descarta palavras em silêncio real do áudio (−45 dB, ≥ 1 s) e frases curtas isoladas (alucinação do Whisper); corrige "Xerimbom" → "Cheirin Bão". **Ainda pode sobrar alucinação em trecho com ruído de ambiente: conferir `frases.txt`.** |
Testado em 18/11/2026 no vídeo de reação do Marcus (88 s): achou a fala de abertura (0,05–2,0 s) em ~2 s. Segundo teste (carro do Eduardo, 75 s, HLG): 188 palavras e 11 frases em segundos; **o whisper-cli devolve palavras coladas (fim = início da próxima), então o tempo das palavras NÃO serve para achar pausas, e silêncio por dB absoluto não funciona com ruído de carro (0 achados).** Para respiros use o corte por onda do editor-video (`helpers/respiros.py`, limiar relativo) na etapa de cortes. Vídeo do carro: `ferramentas/carro-0830.py preparar` já converte HDR→SDR (`avconvert`, confere bt709), transcreve com tempos finos e marca muletas/repetições (plano em `~/Movies/agencia-carro/<nome>/plano.json`; cópia em `_CLAUDE/plano-carro.json`).

## Passo a passo
1. Status/pendências. 2. `preparar.py` (inventário; conversão HDR→SDR com ffmpeg se houver alerta; transcrição). 3. Sync (se houver áudio/tela externos; script a escrever na 1ª vez). 4. Conferir `frases.txt`, procurar trechos com som e sem palavra e retranscrever sem contexto; anotar em `buracos_para_retranscrever`. 5. Silêncios e notas. 6. `--etapa preparar=concluido` (ou aguardando se algo pede o CEO).

## Resumo no chat
Duração do bruto, fps/HDR tratados, nº de frases, buracos retranscritos, notas achadas, alertas.


## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto; nada vai ao ar sem o OK do CEO.
- Falar com o CEO em português, curto.
