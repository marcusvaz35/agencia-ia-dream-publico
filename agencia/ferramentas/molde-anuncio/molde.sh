#!/bin/zsh
# Molde de anúncio: molde.sh <pasta-do-criativo> [--so-som] [--rapido] [--workers N] [--sem-editavel] [--sem-conferencia]
args=()
for a in "$@"; do if [[ -d "$a" ]]; then args+=("${a:A}"); else args+=("$a"); fi; done
exec uv run --directory "$HOME/.claude/skills/editor-video" python "${0:A:h}/molde.py" "${args[@]}"
