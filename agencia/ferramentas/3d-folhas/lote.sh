#!/bin/bash
# Lote: para cada personagem, gera a forma local (se faltar) e roda o pipeline completo — UM processo pesado por vez.
# Uso: bash ferramentas/3d-folhas/lote.sh slug1 slug2 ...   (log geral: escritorio/modelos/3d-folhas/lote.log)
RAIZ="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$RAIZ"
LOG="escritorio/modelos/3d-folhas/lote.log"
while pgrep -f gerar_3d_local.py >/dev/null; do sleep 10; done      # espera um gerador que já esteja rodando
PAUSA="escritorio/modelos/3d-folhas/lote.pausa"   # enquanto existir, o lote espera (para refinar sem disputar memória)
for SLUG in "$@"; do
  while [ -f "$PAUSA" ]; do sleep 10; done
  B="escritorio/modelos/3d-folhas/$SLUG"; mkdir -p "$B/opcoes" "$B/trabalho"
  if [ ! -f "$B/opcoes/local2mv-s1.glb" ]; then
    echo "$(date +%H:%M) $SLUG: gerando forma" >> "$LOG"
    PYTORCH_ENABLE_MPS_FALLBACK=1 ~/.venvs/hunyuan3d/bin/python -I ferramentas/3d-folhas/gerar_3d_local.py "$SLUG" 1 30 384 > "$B/opcoes/gerar.out" 2>&1
  fi
  if [ ! -f "$B/opcoes/local2mv-s1.glb" ]; then echo "$(date +%H:%M) $SLUG: FALHOU a forma (ver $B/opcoes/gerar.out)" >> "$LOG"; continue; fi
  [ "$SO_FORMAS" = "1" ] && { echo "$(date +%H:%M) $SLUG: forma pronta" >> "$LOG"; continue; }
  echo "$(date +%H:%M) $SLUG: pipeline" >> "$LOG"
  node escritorio/progresso.mjs desenvolvedor --pct 50 "$SLUG: textura, esqueleto, animações" >/dev/null 2>&1
  bash ferramentas/3d-folhas/pipeline.sh "$SLUG" >> "$LOG" 2>&1 || echo "$(date +%H:%M) $SLUG: pipeline com ERRO" >> "$LOG"
  echo "$(date +%H:%M) $SLUG: FIM" >> "$LOG"
done
echo "$(date +%H:%M) LOTE TERMINADO" >> "$LOG"
