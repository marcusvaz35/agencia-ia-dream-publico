---
name: edit-iniciar
description: "Abre a pasta de um vídeo novo, cria o estado (_CLAUDE/projeto.json) e organiza o briefing do CEO sem inventar nada. Use em /edit-iniciar, quando o CEO pedir um vídeo novo ou mandar um bruto."
---

# edit-iniciar

Abre o projeto e organiza o briefing. Não analisa nenhum arquivo.

- **Lê:** pedido do CEO, `clientes/<cliente>/FICHA.md`, `PROJETO.md` se for da Agência, notas 🧠 do tipo de vídeo.
- **Escreve:** `_CLAUDE/projeto.json`, `_CLAUDE/aprendizados.md`, `_CLAUDE/briefing.md`.
- **Próximo passo:** `/edit-preparar`

## Ofício (guia: `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/etapa-iniciar-preparar.md`, seção Iniciar)
- **Pasta:** `entregas/clientes/<cliente>/videos/AAAA-MM-DD/<nome>/` (ou a pasta que o CEO indicar). Se faltar subpasta (`Brutos/`, `Assets/`, `Renders/`), pergunte antes de criar (vazia). Se a pasta não parecer um projeto, pergunte se foi aberta no lugar certo.
- **Projeto já iniciado** (existe `projeto.json`): não sobrescreva; mostre o status e pergunte se é só atualizar o briefing.
- **Tipo** (reel, react, podcast, palestra, explicativo, youtube) e **perfil** (padrão `agencia`).
- **Briefing:** peça numa mensagem curta ("Me conta, do jeito que vier, sobre o que é esse vídeo e qualquer direcionamento"). Organize sem inventar tom, público ou ideia que ele não disse. Seções: sobre o vídeo, direcionamentos, observações por etapa; omita as vazias. Inclua cliente, horário/destino (ex.: 12:00 do Eduardo) e padrão da grade, mais as regras fixas do cliente (ex.: nada de efeitos em palestra).

## Passo a passo
1. `python3 /Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/scripts/estado.py <pasta> init --projeto <nome> --perfil agencia --tipo <tipo> --cliente <cliente>`.
2. Briefing → `_CLAUDE/briefing.md`; mostrar.
3. `--etapa iniciar=concluido`; dizer o que falta para a próxima etapa (brutos na pasta, roteiro, referência).

## Resumo no chat
Tipo, etapas que o vídeo usa, o que falta. Fechar conforme regras comuns §4.


## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto; nada vai ao ar sem o OK do CEO.
- Falar com o CEO em português, curto.
