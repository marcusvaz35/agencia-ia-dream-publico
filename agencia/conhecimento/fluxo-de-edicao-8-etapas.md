# Fluxo de edição em 8 etapas (Lucas Leite) — como a Agência usa

**Origem:** skill gratuita `fluxo-de-edicao` do Lucas Leite (https://github.com/LeiteZ/fluxo-de-edicao, licença MIT), baixada em 17/11/2026 a pedido do CEO. Só texto (sem scripts). Instalada em `~/.claude/skills/fluxo-de-edicao` (rodar `/fluxo-de-edicao` monta um fluxo próprio) e copiada para `conhecimento/fluxo-de-edicao/` (guias e modelos para os agentes lerem). **Responsáveis:** `editor-de-video`, `editor-de-palestras`, `editor-viral-podcast` (os três). Os padrões da Agência (headline, legenda, zona segura, −14 LUFS, gancho, nada ao ar sem OK) **mandam** por cima; o fluxo é o jeito de trabalhar, não o gosto.

## As 8 etapas (referência)
1. **iniciar** — abre o projeto, organiza o briefing (pedido do CEO, cliente, horário, referência).
2. **preparar** — inventário da mídia, sincronia, transcrição com tempo por palavra, notas de edição faladas.
3. **cortes** — escolhe takes, tira erros e pausas, primeiro corte limpo (ver `conhecimento/fluxo-de-edicao/guias/etapa-cortes.md`).
4. **motion-mapa** — planeja animações e câmera, sem animar.
5. **assets** — logos, ícones, prints que as animações precisam.
6. **motion-render** — constrói e renderiza cada animação (HyperFrames).
7. **câmera** — zooms e movimentos casados com a fala e as animações.
8. **sfx** — efeitos sonoros em camadas (Real SFX/Earshot; nunca em palestra/podcast).
Adaptar: Reels simples juntam etapas e pulam assets; vídeo sem animação pula 4–6; palestra/podcast: 1–3 e entrega (sem sfx, sem motion).

## Princípios que passam a valer (guias/principios-do-fluxo.md)
1. **Uma etapa por vez, etapa anterior TRAVADA.** Se algo aprovado mudar (corte mudou depois das animações), avisar o que refazer. Nada de encadear etapas sozinho.
2. **Planejar inteiro, executar por partes** (render, câmera, som podem ir por trecho).
3. **Memória nos arquivos:** pasta `_CLAUDE/` por vídeo com `projeto.json` (estado: decisões, status, pendências) para poder limpar o chat sem perder nada.
4. **Claude decide (texto), scripts calculam** (tempos, frames, bordas de corte pela energia do áudio, níveis). Script bom fica em `ferramentas/` e é reaproveitado.
5. **Ponto salvo e pendência:** só dar a etapa como pronta depois de aplicar as revisões; pendência fica anotada.
6. **Caderno de aprendizados:** toda correção do CEO que vale para outros vídeos vira linha `- [ ] etapa · o que foi pedido · data`; só vira regra quando o CEO disser "aplica os aprendizados". (Casa com o curador do segundo cérebro.)
7. **Gosto separado de ofício:** o gosto (perfil) está nos padrões do CEO (`conhecimento/`, notas 🧠); o ofício vem dos guias.
8. **Tendência, não regra** nas decisões criativas; regras técnicas (sincronia, áudio, formato) são firmes.
9. **Segurança:** nunca mover/renomear/apagar arquivos do CEO; nunca sobrescrever entrega (sempre `_v02`); apagar = mover para pasta de espera; mudança no fluxo só com o "sim" do CEO.
10. **Conferir antes de confiar:** formato de entrega novo (XML/Premiere, etc.) começa por arquivo de TESTE curto que o CEO confere; ao mexer em script que funciona, comparar com um vídeo de teste congelado (regressão).
11. **Economia de limite:** ler resumos/recortes, não arquivos inteiros; render em segundo plano; modelo mais capaz só nas etapas de cortes, motion e câmera.

## Guias para ler quando a etapa pedir (em `conhecimento/fluxo-de-edicao/guias/`)
`etapa-iniciar-preparar` · `etapa-cortes` · `etapa-motion-mapa` · `etapa-assets` · `etapa-motion-render` · `etapa-camera` · `etapa-sfx` · `oficio-motion` (curvas, ritmo) · `hyperframes` (armadilhas do HyperFrames) · `entrega-no-editor` (XML do Premiere e render) · `referencias` (analisar referência e criar perfil) · `decisoes`. Modelos de skill/estado em `modelos/`.

## Como aplicar na Agência
- Todo pedido novo de edição: o editor abre `_CLAUDE/projeto.json` na pasta de entrega do vídeo, anota o briefing e segue as etapas que se aplicam, dizendo ao CEO em que etapa está (também pelo anel: `node escritorio/progresso.mjs <slug> <feito> <total> "<etapa>"`).
- Guias de ofício (motion, câmera, sfx, HyperFrames) complementam `conhecimento/motion-em-codigo-estilo-hud-verde.md`, `conhecimento/efeitos-sonoros.md` e `conhecimento/edicao-video.md`; em conflito, vale o que o CEO já definiu.
- Para um perfil/cliente novo, rodar `/fluxo-de-edicao` e guardar o resultado como perfil em `clientes/<nome>/`.

## Montado para a Agência (CEO, 18/11/2026)
Rodado o `/fluxo-de-edicao`: decisões em `ferramentas/edicao/montagem.md`; perfil `ferramentas/edicao/perfis/agencia/` (identidade, cortes, motion, câmera, som, catálogo, com origem de cada regra); skills `/editar` (mestra) + `edit-iniciar`, `edit-preparar`, `edit-cortes`, `edit-motion-mapa`, `edit-assets`, `edit-motion-render`, `edit-camera`, `edit-sfx`, `edit-entrega` em `~/.claude/skills/` (regras em `~/.claude/skills/editar/regras-comuns.md`). Revisão sem programa (vídeo pronto, correção pelo chat com o tempo); 9ª etapa = entrega. Palestra/podcast/react: iniciar, preparar, cortes, entrega. Scripts: `ferramentas/edicao/scripts/estado.py` e `preparar.py`. Para editar: abrir o Claude Code e digitar `/editar`.
