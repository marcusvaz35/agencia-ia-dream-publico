#!/bin/bash
# Recorta os personagens das folhas (grátis, local). Uso, na pasta "Agencia IA Dream":
#   bash ferramentas/recortar-personagens.sh                 → todos
#   bash ferramentas/recortar-personagens.sh gerente-geral   → só um (ou vários)
# Escolhe sozinho um SDK do macOS compatível com o Swift instalado (alguns Macs têm SDK mais novo que o compilador).
cd "$(dirname "$0")/.." || exit 1
if swift ferramentas/recortar-personagens.swift --versao >/dev/null 2>&1; then exec swift ferramentas/recortar-personagens.swift "$@"; fi
for sdk in /Library/Developer/CommandLineTools/SDKs/MacOSX26*.sdk /Library/Developer/CommandLineTools/SDKs/MacOSX15*.sdk; do
  [ -d "$sdk" ] || continue
  if SDKROOT="$sdk" swift ferramentas/recortar-personagens.swift --versao >/dev/null 2>&1; then SDKROOT="$sdk" exec swift ferramentas/recortar-personagens.swift "$@"; fi
done
echo "Não achei um SDK do macOS que funcione com o Swift deste Mac. Rode: xcode-select --install" >&2; exit 1
