# YouTube Mistérios & Suspense — arquitetura do agente (CEO, 16/11/2026)

Responsável: `especialista-youtube` (prompt mestre em `.claude/agents/especialista-youtube.md`). **Estado em 16/11/2026: arquitetura ESPECIFICADA; nada implantado** (sem n8n, sem APIs conectadas, sem pesquisa real, sem episódio piloto). Nada vai ao ar sem OK do CEO; gasto de créditos só com OK.

## Configuração oficial
Nicho: mistérios e suspense (comparar subnichos antes de fechar) · 16:9 · **7 vídeos/semana** · 10–15 min (~1.300–2.100 palavras, 35–60 planos por episódio) · português do Brasil · aprovação humana **só no final** de cada vídeo · estilo inicial: ilustração cinematográfica de suspense + zoom/panorâmica/parallax + clipes animados pontuais · 1920×1080, 30 fps, AAC normalizado, SRT revisado, thumbnail 1280×720 (versão de teste + final) · 1 voz principal brasileira · meta: 7 oportunidades prontas, 7 episódios planejados na semana, **3 de reserva**.

## Pilha técnica
n8n self-hosted (modo fila: `EXECUTIONS_MODE=queue`, PostgreSQL + Redis, `GENERIC_TIMEZONE=America/Sao_Paulo`) · YouTube Data API v3 (pesquisa com chave de API; upload/agendamento com OAuth 2.0 do CEO) · YouTube Analytics API · LLM (roteiro/análise) · ElevenLabs (narração, preferir modo assíncrono) · gerador de imagens · gerador de vídeo (pontual) · FFmpeg + serviço Python de renderização (recebe `manifest.json` → MP4 + relatório de validação + prévia) · PostgreSQL (fonte oficial de estados) · armazenamento S3 compatível · painel web de aprovação (login + auditoria). Segredos só em variáveis protegidas/gerenciador de segredos, HTTPS, backups, logs sem token; credencial de publicação acessível só ao workflow de upload/agendamento.

## Os 8 workflows (independentes, ligados por banco e mudança de status)
| # | Nome | Quando | Saída |
|---|---|---|---|
| 01 | Radar internacional | diário 02h | candidatos no banco (≥ 500 mil views, índice de explosão) |
| 02 | Seleção das 7 oportunidades | diário 03h | 7 priorizadas + reserva de ideias |
| 03 | Roteirista de suspense | fila de produção | roteiro + storyboard (controles técnicos automáticos) |
| 04 | Narração ElevenLabs | após o roteiro | narração final + transcrição |
| 05 | Estúdio visual de IA | após o storyboard | referências, cenas, clipes |
| 06 | Montagem e embalagem | após as mídias | vídeo (FFmpeg), legendas, 3 thumbnails, título, descrição |
| 07 | Revisão e publicação | após a renderização | verificações → upload PRIVADO → prévia → decisão → agendamento só após aprovação |
| 08 | Analytics e otimização | diário 09h | relatório e recomendações para a próxima mineração |
Seleção diária de 7 oportunidades **não** significa 7 vídeos produzidos no dia: a fila de produção libera só o necessário para 7 publicações/semana + reserva.

## Mineração (workflow 01)
Consultas iniciais em inglês (ex.: mystery stories with unexpected endings · creepy stories animated · unexplained mysteries stories · psychological thriller stories · mysterious disappearance stories · dark mystery storytelling · strange events stories), ampliadas pela IA. Chamada: `GET /youtube/v3/search` (`part=snippet`, `type=video`, `order=viewCount`, `publishedAfter` = 1º/jan do ano corrente, `publishedBefore` = amanhã, `maxResults=50`) → `videos.list` (views, duração, canal) → `channels.list` (inscritos) → cálculo → filtro → banco (aprovados e descartados, com o motivo). Filtro: `views ≥ 500000 && subscribers > 0 && views > subscribers`; `índice = views / subscribers`; `views/dia = views / max(1, idade em dias)`. Canal sem inscritos públicos não passa no filtro principal. Repetir com termos e janelas de datas diferentes (a API pode devolver resultados incompletos ao combinar filtros). Cota diária de `search.list`/`videos.insert` limitada: monitorar no Google Cloud.
Faixas do índice (critério nosso, não do YouTube): <1x fora · 1–1,99x potencial · 2–4,99x forte · 5–9,99x muito forte · ≥10x prioridade máxima.

## Banco (PostgreSQL) e pastas
Tabelas: channels · source_videos · mining_runs · opportunities · episodes · scenes · assets · render_jobs · approvals · publications · analytics_snapshots · usage_costs. Cada episódio tem ID único (EP-0001…) usado em pastas, registros, jobs e publicações; o banco impede publicar o mesmo episódio duas vezes mesmo após reinício.
Pastas no projeto: `entregas/youtube/` → `brand/` (identidade, vozes) · `pesquisa/AAAA-MM-DD/` · `episodios/EP-0001/` (source-analysis.json, original-premise.md, script.md, storyboard.json, characters/, scenes/, audio/, subtitles/, thumbnails/, render/final.mp4 + quality-report.json, metadata.json) · `relatorios/diario|semanal/`.

## Aprovação e publicação
Fluxo: `RENDERIZADO → VALIDADO → UPLOAD PRIVADO → AGUARDANDO APROVAÇÃO → AGENDADO → PUBLICADO`. Painel mostra player do vídeo privado, roteiro, título, descrição, thumbnail e relatório técnico; três decisões: **aprovar e agendar · pedir alterações · rejeitar**. A decisão é autenticada, ligada à **versão exata** do vídeo (mudou arquivo principal → nova aprovação) e é a única autorização para a chamada de agendamento (`status.publishAt`). Upload sempre com `privacyStatus=private` explícito (desde 02/11/2026 o YouTube não mantém mais privados os uploads de projetos de API não verificados — não usar isso como segurança). Verificar horário futuro, processamento e estado retornado pelo YouTube. Ausência de resposta nunca é aprovação.

## Controle de qualidade antes da revisão humana
Roteiro original · narração completa · consistência das cenas (modelo visual + testes técnicos; personagem que muda, objeto que some, quebra de estilo → regenerar) · título e thumbnail coerentes com a história · integridade do arquivo · legendas, duração, formato · licenciamento · divulgação de conteúdo sintético · vídeo privado no YouTube. Falhou algo obrigatório → não vai para agendamento.

## Limites
Teto de gasto por episódio e teto mensal configurável (≈ 30 vídeos/mês); ao atingir o teto, novas produções pausam sem bloquear o que já está em revisão. Testes antes de liberar a produção recorrente: idempotência (sem vídeo/cobrança duplicados) · recuperação após falha de API/render · limite de créditos · originalidade editorial · integridade de áudio/imagem/vídeo · bloqueio de agendamento sem aprovação · registro auditável · validação de horários.
Direitos: viral não é reproduzível. Roteiro, personagens, cenas e narrativa são criação própria; alteração superficial de obra de terceiros pode impedir a monetização (conteúdo reutilizado/em massa).

## Próximo passo técnico sugerido
Implementar primeiro os workflows **01 e 02** e validar se encontram e classificam 7 vídeos internacionais de mistério/suspense; só depois ligar produção audiovisual completa.
