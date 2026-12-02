# Montagem do fluxo de edição

Fase atual: 6 concluída para o tipo carro (teste completo iniciar→entrega no carro IMG_3097, 18/11/2026); falta testar reel/explicativo (motion, câmera, sfx) e palestra · Atualizado em 2026-11-18

## Ambiente
- Sistema: macOS 26.6.2 (Apple M5, arm64, sem GPU NVIDIA) · Python 3.13 · FFmpeg 8.1.2 · Node 26.7 (npx) · Git 2.50 · uv 0.13 · whisper-cli · yt-dlp
- Já instalado (skills): editor-video (EDIT IA PRO), hyperframes, hyperframes-cli, hyperframes-registry, media-use, motion-agencia, real-sfx; Earshot (MCP).
- Instalado nesta montagem: nada novo (só a skill fluxo-de-edicao).

## Decisões (CEO, 17–18/11/2026)
- Revisão: vídeo pronto, sem programa (o CEO assiste e corrige pelo chat com o tempo). Premiere só em peça específica quando o CEO pedir (regra: `conhecimento/premiere-legendas-e-destaques.md`).
- Tipo e formato: Reels, reacts, cortes de podcast e palestras em 9:16 1080x1920, 30 fps, bt709, −14 LUFS; YouTube longo 16:9 (−16 LUFS).
- Pastas: projeto `entregas/clientes/<cliente>/videos/AAAA-MM-DD/` com `_CLAUDE/` dentro; ferramentas `ferramentas/edicao/`.
- Transcrição: local, whisper-cli (large-v3-turbo) com tempo por palavra, mantendo hesitações e lista de termos (Cheirin Bão, Edits, HyperFrames, nomes de clientes). Armadilha: procurar trecho com som e sem palavra e retranscrever.
- Notas faladas: "nota de edição, usa esse take, fim da nota" (+ frase de abertura da reação do Marcus).
- Animação: só Reels/explicativos/promos/tecnologia, HyperFrames; palestra e podcast sem motion.
- Câmera: zoom/punch só em Reels e explicativos; calibrar intensidade.
- Som: Real SFX/Earshot só em Reels, explicativos, reacts e promos; nunca palestra/podcast; música só com OK do CEO.
- Revisões: o CEO aprova pelo chat depois dos cortes e do vídeo final, citando o tempo ("1:12 mais lento").
- Nomes: prefixo `edit-`; skill mestra `/editar`.

## Perfil
- agencia: `ferramentas/edicao/perfis/agencia/` — identidade, estilo-cortes, estilo-motion, estilo-camera, estilo-som, catalogo escritos a partir dos padrões já ensinados (com origem). Falta: análise medida de referências novas (`referencias/` e `analises/` vazias; o CEO pode trazer 5–10 trechos).

## Fluxo aprovado (CEO, 18/11/2026)
1. edit-iniciar — abre a pasta do vídeo, `_CLAUDE/projeto.json`, briefing (pedido, cliente, horário, tipo).
2. edit-preparar — inventário da mídia, HDR→SDR, sincronia, transcrição por palavra, notas faladas.
3. edit-cortes — takes, respiros, muletas, gancho, narrativa; portão.
4. edit-motion-mapa — plano das animações e da câmera (sem animar). Pula em palestra/podcast.
5. edit-assets — logos, ícones, prints. Pula em Reels simples.
6. edit-motion-render — HyperFrames por cena/trecho.
7. edit-camera — zoom/punch casados com fala e animações.
8. edit-sfx — Real SFX/Earshot em camadas.
9. edit-entrega — render final, loudness e portão, prévia leve, aviso ao CEO, legenda de Instagram (nada ao ar sem OK).
+ `/editar` (skill mestra) e regras comuns.

## Skills escritas
- [x] regras comuns (`~/.claude/skills/editar/regras-comuns.md`)
- [x] /editar (skill mestra)
- [x] edit-iniciar, edit-preparar, edit-cortes, edit-motion-mapa, edit-assets, edit-motion-render, edit-camera, edit-sfx, edit-entrega
- Scripts escritos: `scripts/estado.py` (estado do vídeo, testado) e `scripts/preparar.py` (testado no vídeo de reação do Marcus). Faltam, a escrever na 1ª vez que a etapa rodar num vídeo real: sync, conversão da fala para o tempo do corte, render de cortes, portão de palestra/YouTube, folha de contato de assets, mixagem.

## Teste 1 (18/11/2026) — carro 08:30 do Eduardo, IMG_3097 (tipo `carro`)
- iniciar → preparar → cortes → entrega rodaram pelo `/editar` com o OK do CEO em cada etapa. Motor do carro: `ferramentas/carro-0830.py` (preparar/renderizar); estado em `_CLAUDE/projeto.json`. Final 66,3 s, −14,1 LUFS, portão PASSOU; aviso por `video-pronto.mjs`; legenda em rascunho (3 versões).
- Aprendizados: whisper-cli devolve palavras coladas (pausas pelo corte por onda, não pelos tempos); silêncio por dB falha com ruído de carro; conferir `VIDEOS-PRONTOS/` antes de refazer (o bruto já tinha sido entregue em 16/11); headline quebra em "…maior que a / que Deus escreveu?" (ajuste opcional).

## Próximo passo
Rodar o fluxo inteiro num clipe de 1–3 min real (`/editar`), nascem os scripts que faltam e os primeiros aprendizados entram no caderno; o CEO pode trazer 5–10 referências para medir o perfil (`perfis/agencia/referencias/`).
