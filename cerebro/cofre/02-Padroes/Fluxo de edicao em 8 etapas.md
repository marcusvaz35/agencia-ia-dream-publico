---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, edicao, video, fluxo, skill]
criado: 2026-11-17
resumo: Fluxo de edição em 8 etapas (iniciar, preparar, cortes, motion-mapa, assets, motion-render, câmera, sfx) com etapa travada, estado em _CLAUDE/projeto.json e caderno de aprendizados; skill fluxo-de-edicao do Lucas Leite aplicada aos 3 editores
---
# Fluxo de edição em 8 etapas
- CEO (17/11/2026) pediu para baixar a skill https://github.com/LeiteZ/fluxo-de-edicao (Lucas Leite, MIT; só texto) e pôr na inteligência dos editores e no cérebro. Instalada em `~/.claude/skills/fluxo-de-edicao` (`/fluxo-de-edicao` monta um fluxo próprio com entrevista, referências e skills por etapa); guias copiados para `conhecimento/fluxo-de-edicao/` na Agência; resumo e regras de uso em `conhecimento/fluxo-de-edicao-8-etapas.md`; seção acrescentada em `editor-de-video`, `editor-de-palestras`, `editor-viral-podcast` e linha no CLAUDE.md.
- Etapas: iniciar → preparar (transcrição por palavra) → cortes → motion-mapa → assets → motion-render (HyperFrames) → câmera → sfx. Adaptar por tipo (palestra/podcast: sem motion e sem sfx).
- Princípios: uma etapa por vez com a anterior TRAVADA; estado do vídeo em `_CLAUDE/projeto.json` (dá para limpar o chat); Claude decide pelo texto e scripts calculam; caderno de aprendizados (correção do CEO que vale para outros vídeos → só vira regra com "aplica os aprendizados"); ofício separado de gosto; nunca sobrescrever entrega (`_v02`) nem apagar arquivo do CEO; formato novo começa por arquivo de teste curto; economia de limite.
- Os padrões do CEO (gancho, headline, legenda, zona segura, −14 LUFS, Premiere + Helvetica Neue, tela dividida com fala primeiro, nada ao ar sem OK) mandam por cima. Liga com [[Editar no Premiere com legendas Helvetica Neue]] e [[Editor Viral AI - inteligencia do editor de podcasts]].

Projetos: [[Agencia IA Dream]]
