#!/bin/zsh
# Roda o molde em vários criativos em 2 filas ao mesmo tempo (4 workers do HyperFrames cada) e mostra o resumo no fim.
#   lote.sh <pasta1> <pasta2> ...        (PARALELO=1 lote.sh ... para uma fila só, com 8 workers)
P=${PARALELO:-2}; W=$(( P > 1 ? 4 : 8 )); AQUI="${0:A:h}"
inicio=$(date +%s); pastas=()
for d in "$@"; do pastas+=("${d:A}"); done
um() {
  local d="$1" t0=$(date +%s); mkdir -p "$d/_CLAUDE"
  "$AQUI/molde.sh" "$d" --workers $W > "$d/_CLAUDE/molde-ultimo.log" 2>&1
  echo "${d:t}: saiu com $? em $(( $(date +%s) - t0 )) s"
}
fila() {                                   # fila k pega os criativos k, k+P, k+2P...
  local k=$1 i
  for (( i = k; i <= ${#pastas}; i += P )); do um "${pastas[$i]}"; done
}
for (( k = 1; k <= P; k++ )); do fila $k & done
wait
echo "lote: $(( $(date +%s) - inicio )) s no relógio"
uv run --directory "$HOME/.claude/skills/editor-video" python "$AQUI/resumo.py" "${pastas[@]}"
