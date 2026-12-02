---
name: editar
description: "Ponto de entrada da edição de vídeo da Agência IA Dream (fluxo em 9 etapas): mostra onde o vídeo está (etapas, pendências, alertas, aprendizados anotados) e abre a skill da etapa certa. Também aplica os aprendizados (/editar aprendizados). Use em /editar, ao abrir ou retomar um vídeo, depois de um /clear, ou quando o CEO perguntar em que pé está a edição."
---

# editar

Fluxo: edit-iniciar → edit-preparar → edit-cortes → edit-motion-mapa → edit-assets → edit-motion-render → edit-camera → edit-sfx → edit-entrega

Antes de tudo, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

Por tipo de vídeo (o `init` já marca o que não se usa como `nao_precisa`):
- **palestra / podcast / react:** iniciar, preparar, cortes, entrega (sem motion, câmera nem sfx; react = tela dividida, fala do Marcus primeiro quando houver).
- **reel:** iniciar, preparar, cortes, motion-mapa, motion-render, câmera, sfx, entrega (pula assets, salvo se faltar logo/print).
- **explicativo / youtube:** as 9.

## /editar
1. **Sem projeto:** se não existir `_CLAUDE/projeto.json` na pasta atual (ou na pasta do vídeo citada), diga que o vídeo ainda não foi iniciado e ofereça a `edit-iniciar`.
2. **Status:** rode `python3 /Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/scripts/estado.py <pasta> status` e mostre curto: etapas, pendências, alertas e aprendizados anotados.
3. **Próximo passo:** diga qual é e pergunte se segue. Com o "sim", abra a skill da etapa. Etapa aguardando revisão: continuar essa, nunca pular. Alerta de algo desatualizado: mostrar e esperar a decisão. CEO pediu outra etapa/trecho: abrir essa.
4. **Uma etapa por vez.** Não encadear sozinho e não dar `/clear` (é do CEO).
5. **Modelo sugerido** (uma linha): iniciar/assets: o mais leve; preparar: intermediário; cortes, motion-mapa, motion-render, câmera: o mais capaz com esforço alto; sfx: o mais capaz, esforço médio; entrega: intermediário. Trocar depois do `/clear` não custa nada.

## /editar rápido <arquivo do vídeo> (piloto automático, tipo CARRO 08:30; CEO, 18/11/2026)
Um comando, duas decisões do CEO (o gancho e a aprovação final); o resto roda sozinho.
1. Rode `python3 /Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/scripts/rapido.py novo "<arquivo>" --cliente <cliente> [--horario "08:30 carro"]` (~15 s): abre o projeto, converte o HDR, transcreve, marca muletas e grava 3 opções de gancho em `_CLAUDE/opcoes-gancho.json`.
2. Mostre ao CEO as 3 opções (A/B/C) com a RECOMENDAÇÃO e uma headline curta e fiel para cada (até ~8 palavras; sem criar fala nova). **Decisão 1:** o CEO escolhe (ou diz "a recomendada").
3. Rode `python3 /Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/scripts/rapido.py finalizar "<pasta>" --gancho <i-j> --headline "<texto>"` (~1 min): corta, renderiza, −14 LUFS, mede, portão, prévia leve, avisa o CEO (video-pronto) e escreve o rascunho de legenda. Mostre as medidas reais e a prévia leve. **Decisão 2:** aprovação final. Nada é postado.
4. Depois do OK: melhorar a legenda na voz do cliente (o script deixa um rascunho) e seguir o fluxo normal de publicação com o OK do CEO.
Para outros tipos (react, palestra, reel), use o fluxo normal por etapas.

## /editar aprendizados
Siga a seção 5 das regras comuns.

## Regras
- Não editar vídeo nem rodar scripts de etapa: isso é das skills de cada etapa.
- Nunca mover, renomear ou apagar arquivos do projeto.
- Perfis ficam em `/Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/perfis/`; o `montagem.md` da montagem está em `/Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/montagem.md`.
