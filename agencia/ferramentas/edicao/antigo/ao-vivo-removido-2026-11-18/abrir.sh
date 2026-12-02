#!/bin/bash
# Abre o painel "Estúdio de edição ao vivo" para a pasta do vídeo em edição.
# Uso: abrir.sh <pasta-do-video> [--sem-navegador]
# Liga o servidor (porta 5180, só 127.0.0.1) se ainda não estiver rodando e abre a página no navegador padrão.
DIR="$(cd "$(dirname "$0")" && pwd)"
PASTA="$(cd "$1" 2>/dev/null && pwd)"
[ -z "$PASTA" ] && { echo "Uso: abrir.sh <pasta-do-video>"; exit 1; }
printf '{"pasta": "%s"}\n' "$PASTA" > "$DIR/atual.json"
if ! curl -s -m 1 -o /dev/null http://127.0.0.1:5180/api/estado; then
  nohup node "$DIR/servidor.mjs" > "$DIR/servidor.log" 2>&1 &
  for i in 1 2 3 4 5 6 7 8; do sleep 0.4; curl -s -m 1 -o /dev/null http://127.0.0.1:5180/api/estado && break; done
fi
[ "$2" = "--sem-navegador" ] || open "http://localhost:5180/"
echo "Painel ao vivo: http://localhost:5180/  (pasta: $PASTA)"
