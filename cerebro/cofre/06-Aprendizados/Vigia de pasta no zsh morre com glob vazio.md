---
tipo: aprendizado
projetos: [todos]
tags: [aprendizado, shell, monitor]
criado: 2026-11-28
atualizado: 2026-11-28
resumo: No Mac os comandos rodam em zsh; um vigia de pasta com glob (pasta/*/ARQ.txt) morre com "no matches found" enquanto o arquivo ainda não existe. Usar find.
---
# Vigia de pasta no zsh morre com glob vazio

- **28/11/2026:** o vigia que esperava o `PRONTO-CORTE.txt` dos cortes da Jéssika saiu com erro 1 logo no começo. A mensagem foi `no matches found`: no zsh, um glob sem resultado derruba o comando, diferente do bash.
- **Como fazer:** listar com `find "<pasta>" -maxdepth 2 -name ARQ.txt 2>/dev/null` dentro de `while read`. Outra saída é `setopt null_glob`.
- Vale para todo laço de espera (Monitor, `until`) que procura arquivo que ainda vai ser criado.

Projetos: [[Agencia IA Dream]]
- **29/11/2026, outro tropeço de shell em lote:** dentro de `while IFS= read -r x; do ... done < lista`, um comando que lê o stdin (uv run/python, ffmpeg sem -nostdin) consome o resto da lista, e o laço termina depois do 1º item. Sempre usar `</dev/null` nesses comandos (ou `ffmpeg -nostdin`).
