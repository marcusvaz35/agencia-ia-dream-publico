---
tipo: preferencia
projetos: [Agencia IA Dream]
tags: [edicao, efeitos-sonoros, sfx, pasta-do-ceo, regra-fixa]
criado: 2026-11-24
atualizado: 2026-11-24
resumo: Todo efeito sonoro de edição sai da pasta do CEO "efeitos sonoros pro claud" (61 sons catalogados em ferramentas/sfx-ceo/); outras bibliotecas só se faltar o tipo de som
---
# Efeitos sonoros sempre da pasta do CEO

- O CEO pediu em 24/11/2026: "deixe isso registrado no cérebro, eu quero que você use os efeitos sonoros que já passei pra você, que estão no HD 1TB na pasta Efeitos sonoros claude". O pedido veio depois de três entregas do dia saírem com os sons da biblioteca woven.
- **Pasta:** `/Volumes/HD 1TB/efeitos sonoros pro claud/`. Tem 11 sons soltos e o "PACK 30 EFEITOS SONOROS", com 50 vídeos sem nome; o som é o áudio de cada um. A pasta é só lida.
- **Catálogo:** `ferramentas/sfx-ceo/`, com `catalogo.json`, `wav/` e `LEIA-ME.md`. Cada som tem tipo, uso e marcação de "maduro", identificados pelo som com o Earshot.
  - 45 dos 61 são maduros: boom, hit com cauda, whoosh grave ou rápido e swell reverso.
  - Bipe nextel, catraca, motor, chaves, zumbido, impressora, explosão e trechos de música só entram se o CEO pedir.
- **Como aplicar:**
  - boom ou hit na prova, whoosh grave nas trocas grandes, swish na entrada de texto e swell antes do cartão final;
  - de 10 a 18 dB abaixo da voz;
  - woven e Earshot só se faltar o tipo de som, dito na entrega;
  - palestra continua sem efeito.
- **Onde está a regra:** CLAUDE.md, `conhecimento/efeitos-sonoros.md`, os agentes de edição, a skill `edit-sfx`, o molde de anúncio e o Real SFX (biblioteca `ceo`).
- Ver [[Efeitos sonoros maduros sem som infantil]], [[Efeitos sonoros do CEO para edicao]] e [[Agencia IA Dream]].
- 24/11/2026, medido: dos sons marcados como swell reverso, só o `pack-12` sobe até o fim. O `pack-48`, o `pack-10` e o `pack-20` têm pulsos e foram remarcados no catálogo como "textura com pulsos".
- **29/11/2026 — subpasta "so use esses":** o CEO reprovou os sons do pack (boom, whoosh, pack-xx) no corte de pregação: "esses efeitos sonoros não foi o que pedi pra usar, é pra usar os que estão nessa pasta". Criou `efeitos sonoros pro claud/so use esses/` com 3 itens: Click 1 (entrada de palavra), Riser 1 (antes de palavra grande) e o film burn em vídeo com som (transição forte e final). Quando essa subpasta existir, usar SÓ ela. Detalhes em `ferramentas/sfx-ceo/LEIA-ME.md`.

- **01/12/2026:** no pedido dos 3 cortes de "Limpe sua atmosfera" o CEO repetiu "use somente os efeitos sonoros que já indiquei": em culto valem só os 3 da subpasta "so use esses" (Click 1, Riser 1, film burn). Pediu também ganchos fortes que já deem o contexto do conteúdo.
