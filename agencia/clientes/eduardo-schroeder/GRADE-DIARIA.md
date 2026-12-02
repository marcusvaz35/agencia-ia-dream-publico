# Grade diária — @schroedereduardo

Definida pelo CEO em 10/11/2026. São **5 publicações por dia**. Todos os agentes que trabalham para o Eduardo seguem esta grade.
Pilares da mensagem: **empresário · cristão · franquia** (ver `FICHA.md`).

## Fluxo (confirmado pelo CEO)
**`especialista-instagram` minera → `social-media` confere a agenda e distribui as demandas (briefing com prazo) → `editor-de-video` produz TODOS os vídeos → aviso ao CEO (`VIDEOS-PRONTOS/AAAA-MM-DD/`) → CEO aprova → `social-media` agenda (com OK) e cuida dos comentários (respostas aprovadas pelo CEO).**

| Hora | O que sai | Origem | Quem faz | Como |
|---|---|---|---|---|
| **06:00** | Frase motivacional/espiritual, **cartão de fundo escuro** (máx. 5 s) | Frase **minerada** (viral validada) | **especialista-frases** (minera, gera, agenda com OK) | `ferramentas/frase-sobre-video.py` **sem** `--video` (cartão preto, serifa, aspas douradas) |
| **08:30** | Vídeo do Eduardo no carro | Bruto enviado **diariamente pelo CEO** (`videos-brutos/AAAA-MM-DD/carro/`) | **editor** | EDIT IA PRO — edição simples/orgânica |
| **12:00** | Expertise: franquias, visão de dono, negócios e Deus | **Cortes de podcast** (`videos-brutos/podcast/`) | **editor-viral-podcast** | EDIT IA PRO — corte de podcast |
| **16:00** | **Tela dividida**: vídeo minerado em cima, Eduardo embaixo | Vídeo **minerado** (motivacional, empresários, visão de dono, Deus, esperança) + reação | minerador → **editor** | EDIT IA PRO — tela dividida |
| **18:00** | Frase sobre vídeo do Eduardo (máx. 5 s) | Frase minerada + vídeo de `videos-brutos/Videos bases para textos/` | minerador → **editor** | `ferramentas/frase-sobre-video.py` **com** `--video` |

**Legenda fixa dos posts de frase (definida pelo CEO):** 06:00 → `Amém 🙏🏻` · 18:00 → `@schroedereduardo`.

**Música de fundo (obrigatória nas frases, definida pelo CEO):**
- **06:00** → `videos-brutos/In This Shirt [-iNHtdL-zu4].mp3`
- **18:00** → `videos-brutos/Sparks (Instrumental) [ve5au_E5qVI].mp3`
Depois de gerar a frase: `ferramentas/adicionar-musica.sh "<vídeo>" "<música do horário>"` (pula o silêncio inicial, volume ~ −14 LUFS, entrada/saída suaves).

**Vídeos gravados no iPhone em HDR** (ex.: reações da pasta "Tela dividida") ficam estourados se usados direto: o editor converte antes para SDR com `avconvert` (versões em `.../sdr/`). Os originais não são alterados.

**Passagem do minerador para o editor:** os bancos `entregas/clientes/eduardo-schroeder/mineracao/*.csv` (status "estoque") + um briefing do dia em `entregas/clientes/eduardo-schroeder/mineracao/AAAA-MM-DD-para-o-editor.md` (frase das 06h, frase das 18h, vídeo do react com trecho e ideia de reação).

> Nada vai ao ar sem o OK do CEO. A grade organiza a produção; a postagem continua sendo decisão dele.

---

## 06:00 — Frase de impacto (motivacional / espiritual)
> **PADRÃO DO CEO (11/11/2026) — responsável: `especialista-frases`** (minera, gera, avisa e agenda após OK do lote).
> - **Sentimento a repetir** (3 frases do perfil com +1 mi views, prints em `referencias/frase-0600-ref*.webp`): fé com atitude (orar *e* agir), gratidão e bondade de Deus, esperança que termina em promessa positiva; fala direto com a pessoa; paralelismo; 20–35 palavras; frase "mandável".
> - Texto MAIOR (CEO, 11/11/2026): em testes dele, frases com letra maior em vídeos de 5 s retêm mais — a pessoa fica mais tempo lendo. Vale para 06:00 e 18:00, a partir da próxima mineração/produção (as já agendadas ficam como estão). Letra bem grande, ocupando a largura útil da tela, menos palavras por frase se precisar, sempre dentro da zona segura.
> - **Visual:** cartão preto, serifa branca grande centralizada, aspas douradas (abertura em cima à esquerda, fechamento embaixo à direita) e **assinatura `@schroedereduardo` pequena e apagada** logo abaixo do texto — vale para TODAS as frases daqui pra frente.
- **Mineração:** frases que já viralizaram **e** passam nas métricas mínimas (ver `conhecimento/mineracao-viral.md`):
  **≥ 1.000.000 de visualizações · ≥ 5.000 comentários · ≥ 130.000 compartilhamentos.**
- Temas: fé, esperança, perseverança, trabalho, propósito, família, decisões — coerentes com empresário cristão.
- Entrega do minerador: a frase pronta (revisada para português correto), o link do post original, as métricas conferidas, o tema, e se é versículo (citar livro/capítulo/versículo).
- Montagem: o **editor** gera o cartão (máx. 5 s) no padrão visual do perfil — fundo preto, texto branco com serifa, aspas douradas, referência embaixo quando for versículo.
- Legenda do post: 1–3 linhas que ligam a frase à vida/trabalho + pergunta curta. Evitar só "Amém".

## 08:30 — Vídeo do Eduardo no carro (orgânico)

> **PADRÃO DEFINIDO PELO CEO (11/11/2026) — vale acima do resto desta seção.** Referência: `clientes/eduardo-schroeder/referencias/carro-0830-padrao.mp4` (Reel "Não abra a boca, o inimigo está querendo te derrubar", 79,7 s, 720x1280).
> 1. **Gancho forte de fala:** o vídeo abre direto na frase mais forte que o Eduardo diz (ex.: "Não abra a boca…"), sem respiro nem introdução. Pode trazer a frase de outro ponto do vídeo para o começo, desde que seja fala dele e não mude o sentido.
> 2. **Headline poderosa:** caixa **branca** de cantos arredondados, texto **preto, negrito, sem serifa**, até 3 linhas, na altura do **peito** (~68–82% da altura). **Headline CENTRALIZADA (CEO, 11/11/2026):** caixa branca arredondada centralizada na tela e texto preto negrito centralizado dentro dela (cada linha centrada, margem interna igual dos dois lados e em cima/embaixo) — corrigido pelo CEO em 11/11 (antes ficava encostada à esquerda). Fica só nos **primeiros ~5 s** (sai no primeiro corte). O texto é a ideia do gancho, direta e forte.
> 3. **Legenda:** **uma palavra por vez**, branca, negrito, com sombra escura leve, centralizada, logo **acima da headline** (~64% da altura), sincronizada pela fala, do começo ao fim; mantém a pontuação ("vida?", "mesmo,").
> 4. **Corte de respiração:** nenhum silêncio ≥ 0,2 s (a referência não tem nenhum). Cortes secos (jump cut) — sem transição, sem zoom, sem efeito.
> 5. **Corte de fala de pensamento:** tirar "éééé", "entããão", "iiii", "tipo", "né" de muleta, começos falsos e **frases repetidas — fica sempre a versão certa/mais limpa** da frase.
> 6. **Sem** trilha, sem animação, sem lettering extra: o charme é parecer real. Volume ~ −14 LUFS (a referência mede −14,2).
- **Bruto:** `videos-brutos/AAAA-MM-DD/carro/` — são ideias e pensamentos do próprio Eduardo.
- **Edição simples, para parecer orgânico** (`editor-de-video`, método EDIT IA PRO, estilo enxuto):
  1. **Achar o gancho mais forte do vídeo** e trazê-lo para o começo (1–3 s), sem mudar o sentido do que ele disse.
  2. **Cortar pausas e respiros** (nenhum silêncio ≥ 0,25 s).
  3. **Legendar** (legenda dinâmica, até 3 palavras por vez) + caixa com a frase-chave no meio da tela, como no Reel "Não abra a boca, o inimigo está querendo te derrubar".
  4. **Sem** animações, lettering pesado, trilha chamativa ou efeitos — o charme é parecer real.
- Referência de desempenho: o Reel do carro "Toda vez que eu falei dos meus planos…" teve 34,8 mil views e 973 compartilhamentos (a maior taxa de compartilhamento da amostra).

## 12:00 — Expertise (cortes de podcast)
> **Responsável desde 11/11/2026: `editor-viral-podcast`** (entrega PLANO DE EDIÇÃO + cortes). O `editor-de-video` segue com carro, telas e frases.
> Visual igual ao 08:30 (gancho de fala, headline, legenda 1 palavra). **Headline CENTRALIZADA (CEO, 11/11/2026):** caixa branca arredondada centralizada na tela e texto preto negrito centralizado dentro dela (cada linha centrada, margem interna igual dos dois lados e em cima/embaixo).
- **Bruto:** `videos-brutos/podcast/<nome-do-episodio>/` (episódio inteiro).
- **Temas:** franquias, visão de dono, negócios e Deus.
- **Corte** (`editor-de-video`, modelo "Corte de podcast ou conversa" do EDIT IA PRO):
  1. Encontrar trechos que **se sustentam sozinhos**: começo forte, uma ideia, desfecho. **Um clipe = uma promessa.**
  2. Preferir trechos de **opinião forte, história real ou contraste** (ex.: "Se ter 50 franquias é tão bom, por que quem chegou a 1.000 não parou nas 50?") — evitar aula técnica.
  3. Gancho escrito no topo + legenda dinâmica + lettering na frase forte; corte sem respiros.
  4. De cada episódio, entregar um **banco de cortes** (lista com tempo de início/fim, gancho e tema) para abastecer vários dias.
- Este horário é o principal para **lead**: no máximo 1 CTA por semana ("Comente FRANQUIA") quando o funil estiver definido.

## 16:00 — Corte viral em tela dividida (react)

> **REGRA FIXA DO CEO (12/11/2026): em TODA tela dividida das 16:00 a reação do Eduardo vem SOMENTE de `IMG_4919.MOV` e `IMG_4920.MOV` (versões `Tela dividida/sdr/`). Nunca usar outro vídeo dele como reação.**

> **PADRÃO DEFINIDO PELO CEO (11/11/2026) — vale acima do resto desta seção.** Referência visual: `clientes/eduardo-schroeder/referencias/tela-dividida-padrao.jpg`.
> - **Reação do Eduardo: SOMENTE** `videos-brutos/Tela dividida/IMG_4919.MOV` e `IMG_4920.MOV` — sempre as versões convertidas de HDR em `videos-brutos/Tela dividida/sdr/` (não usar os "reacao 1–6").
> - **Layout:** vídeo minerado ocupando a metade de cima inteira (largura toda, sem bordas desfocadas); Eduardo na metade de baixo.
> - **Gancho:** caixa **branca com cantos arredondados**, texto **preto, negrito, sem serifa**, grande (2 linhas no máximo), **centralizada em cima da divisa** entre as duas metades.
> - **Texto do gancho:** a frase mais poderosa da mensagem — o trecho mais impactante que é dito no vídeo ou a ideia central dele, curta e direta (ex.: "Honre pai e mãe e Deus te abençoará em dobro").
> - **Sem @ / crédito do criador** na tela.
- **Mineração:** vídeos sobre **negócio, Deus, pensamentos positivos, palavras de esperança, motivação**, que passam nas mesmas métricas mínimas do vídeo viral (≥ 1 mi views · ≥ 5 mil comentários · ≥ 130 mil compartilhamentos).
- Entrega do minerador: link, criador, métricas conferidas, trecho sugerido (início/fim, idealmente ≤ 60 s) e **ideia de reação** para o Eduardo (o que ele pode dizer/acrescentar).
- **Reação:** o CEO grava o Eduardo reagindo → `videos-brutos/AAAA-MM-DD/reacao/`.
- **Montagem** (`editor-de-video`): 9:16, **vídeo minerado em cima, Eduardo embaixo** (50/50 ou 55/45), legenda sem cobrir rostos, gancho escrito no topo, crédito ao criador original na tela e na legenda.
- **Atenção a direitos:** usar trecho curto, sempre com crédito, e com a reação acrescentando comentário de verdade (não só repostar). Vídeo de terceiro pode receber reclamação de direitos autorais; se o criador pedir remoção, remover.

## 18:00 — Frase sobre vídeo curto do Eduardo
> **REGRA ACIMA DE TODAS (CEO, 30/11/2026):** a frase minerada entra IGUAL, sem mudar o texto, e só se tiver os 3 pontos (comum + novo + emoção). Ver `conhecimento/frases-tres-pontos.md`.
>
> **NOVO ESTILO DO CEO (29/11/2026) — FRASE DE EMPRESÁRIO:**
> - **Tema:** a vida real do empresário e do empreendedor, com verdade crua, identificação e um toque de ironia. Exemplos: "Ser empresário é glamuroso até você ser um", "são ossos do ofício", "o maior patrimônio do negócio é a tua cabeça".
> - **Referências:** `referencias/frase-1800-estilo-empresario/` (ref-1 a ref-5).
> - **Substitui o texto longo de lista.** A frase tem de 1 a 3 blocos curtos (~15–45 palavras), na voz do Eduardo.
> - **Letra SEMPRE bem visível e grande:** de 96 a 64 px, nunca menor (se não couber, encurtar a frase). Branca, negrito, centralizada, com sombra escura.
> - **Margem do Instagram respeitada:** x 140–940 e y 300–1450, para nenhuma palavra ficar cortada nem embaixo dos botões.
> - **Vídeo de vida real do Eduardo:** jatinho, academia, reunião, restaurante, escritório, de `videos-brutos/Videos bases para textos/`.
> - **Gerar com:** `frase-sobre-video.py --empresario <txt> --dur <5–10> --loop --escurecer 0.28`.
> - **Aprovação:** as frases vão para o CEO aprovar antes de virar vídeo.
> **NOVO PADRÃO DO CEO (12/11/2026): TEXTO LONGO que faz pensar** (referência `referencias/frase-1800-texto-longo-ja-percebeu.webp`): abertura curiosa ("Já percebeu que..."), lista numerada de 5–7 observações concretas com o "porquê" (marcas, negócios, pessoas bem-sucedidas, fé e trabalho) e frase de fechamento forte; ~100–170 palavras; texto branco, negrito, CENTRALIZADO, sobre vídeo escurecido do Eduardo. Objetivo: a pessoa ficar lendo (retenção) e comentar. **Os textos minerados vão para o CEO aprovar ANTES de virar vídeo.** Duração do vídeo deve dar tempo de leitura (não mais 5 s). **Produção (12/11): 8 s em loop, texto centralizado, letra máxima que cabe na zona segura; gerar com `frase-sobre-video.py --texto-longo <txt> --dur 8 --loop` + música Sparks.**
> **Texto MAIOR (CEO, 11/11/2026):** em testes dele, frases com letra maior em vídeos de 5 s retêm mais — a pessoa fica mais tempo lendo. Vale para 06:00 e 18:00, a partir da próxima mineração/produção (as já agendadas ficam como estão). Letra bem grande, ocupando a largura útil da tela, menos palavras por frase se precisar, sempre dentro da zona segura.
- **Mineração:** frase do mesmo banco das 06:00 (sem repetir a do dia).
- **Vídeo:** trecho aleatório do Eduardo, **máximo 5 segundos** (bastidor, caminhada, carro, evento).
- Montagem: o **editor** gera com o vídeo base + frase (padrão da referência abaixo).
- **Vídeos base:** `videos-brutos/Videos bases para textos/` (os "reacao 1–6" são o Eduardo na poltrona da loja, igual à referência).
- **Padrão da referência do CEO (3,8 s):** vídeo do Eduardo escurecido em tela cheia; texto branco em negrito, alinhado à esquerda, no meio da tela; "Assim diz o Senhor:" · frase entre aspas · referência do versículo; texto parado, sem animação; áudio adicionado no Instagram.
- **Gerador automático** (`editor-de-video`): `uv run --directory ~/.claude/skills/editor-video python ferramentas/frase-sobre-video.py --video "<base>" --titulo "..." --frase "..." --ref "..." --dur 4 --saida "<arquivo>"` e depois `node ferramentas/video-pronto.mjs` para o CEO aprovar. O CEO pode continuar montando no Edits se preferir.

---

## Rotina semanal do minerador
- Manter **≥ 14 frases** aprovadas em estoque (2 por dia × 7) e **≥ 7 vídeos** para react.
- Registrar tudo em `entregas/clientes/eduardo-schroeder/mineracao/` (`banco-de-frases.csv`, `banco-de-videos-react.csv`).
- Toda segunda: o `analista` cruza o que foi postado com o desempenho e o minerador ajusta os temas.
