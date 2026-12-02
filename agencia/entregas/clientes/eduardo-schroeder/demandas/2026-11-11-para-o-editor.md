# Demandas para o editor-de-video — @schroedereduardo — 11/11/2026
**Resumo:** hoje há pouco material novo. O editor pode adiantar **2 itens já** (a última frase em estoque e, se o CEO liberar, a tela do Madero). O resto **depende de material**: bruto do carro (CEO), episódio de podcast (CEO) e mineração de frases e telas (especialista-instagram). Briefings de cada caso abaixo, já com prazo, para começar assim que o material chegar.
**Status:** briefing pronto. Nada vai ao ar sem o OK do CEO.
**Baseado em:** `GRADE-DIARIA.md`, `social/2026-11-11-checklist.md`, `agenda/2026-semana-46.md`, `mineracao/banco-de-frases.csv`, `mineracao/banco-de-videos-react.csv`, `mineracao/2026-11-11-para-o-editor-telas.md`.
**Regra de rapidez (preferência do CEO):** um render, conferência de poucos quadros, aviso com `node ferramentas/video-pronto.mjs` e pronto.

## A. Pode fazer JÁ (material existe)

### A1. 06:00 de qua 18/11 — cartão com a frase reserva
- **Frase:** "O cliente pode esquecer o preço ou o produto, mas nunca vai esquecer como foi tratado." (banco-de-frases.csv, @paulotatooficial — crédito na legenda)
- **Padrão:** GRADE-DIARIA.md, seção 06:00 — `ferramentas/frase-sobre-video.py` **sem** `--video` (cartão preto, serifa, aspas douradas, máx. 5 s) + `ferramentas/adicionar-musica.sh` com `videos-brutos/In This Shirt [-iNHtdL-zu4].mp3`.
- **Saída:** `entregas/clientes/eduardo-schroeder/videos/2026-11-11/06h-8-cliente-nunca-esquece.mp4` + aviso `video-pronto.mjs ... "06h-frase"`.
- **Legenda do post:** "Amém 🙏🏻" (legenda fixa das 06:00).
- **Prazo:** pronto até **seg 16/11, 12h** (para aprovar e agendar até ter 17/11).
- Obs.: a nota do editor de 10/11 deixou essa frase de fora por ser do mesmo criador do vídeo de 'atendimento' que aguarda decisão. Se o CEO preferir, segura até a mineração nova chegar.

### A2. 16:00 de sex 20/11 — tela dividida Junior Durski (Madero) — **SÓ SE O CEO LIBERAR**
- **Mineração:** `mineracao/2026-11-11-para-o-editor-telas.md`, item 2 (Reel Dby27jovSLr, trecho 0:12–1:05; opcional até 1:47 para incluir "não trabalhamos com franquia"; evitar 1:20–1:33).
- **Padrão:** GRADE-DIARIA.md, seção 16:00, bloco "PADRÃO DEFINIDO PELO CEO (11/11)": minerado na metade de cima inteira, Eduardo embaixo (`videos-brutos/Tela dividida/sdr/IMG_4919-sdr.mp4` ou `IMG_4920-sdr.mp4`), gancho em caixa branca na divisa, **sem @ na tela**. Não sobrepor legenda (o original já tem legenda queimada).
- **Gancho sugerido:** "Começou com 1 restaurante. Hoje são 345." (é fala do entrevistado, não dado conferido).
- **Legenda do post sugerida:** "Ele cresceu com lojas próprias. Eu cresci com franquia. Os dois caminhos pedem coragem e muito trabalho. Qual você escolheria? @schroedereduardo"
- **Prazo:** pronto até **ter 17/11, 18h**. Não começar antes do OK do CEO (risco de imagem citado pelo minerador).

## B. Depende do CEO (bruto) — começar assim que chegar

### B1. 08:30 — carro (13/11, 14/11 e seguintes; 12/11 se o CEO confirmar que o agendamento caiu)
- **Bruto:** `clientes/eduardo-schroeder/videos-brutos/AAAA-MM-DD/carro/` (hoje não existe nenhuma pasta nova).
- **Padrão:** GRADE-DIARIA.md, seção 08:30, bloco "PADRÃO DEFINIDO PELO CEO (11/11)" + referência `clientes/eduardo-schroeder/referencias/carro-0830-padrao.mp4`. Ferramenta rápida: `ferramentas/carro-0830.py`.
- **Gancho/headline:** a frase mais forte que o Eduardo diz no bruto (até 3 linhas, caixa branca à esquerda, primeiros ~5 s).
- **Legenda do post:** 2–3 linhas ligando a fala à vida/trabalho + uma pergunta simples para puxar comentário. Social-media revisa.
- **Prazo:** pronto **até 18h do dia anterior** ao post (ex.: post de 13/11 → pronto qui 12/11 18h). Se o bruto chegar depois das 15h, avisar logo.
- Atenção: o tema "ser pai / proteção" já saiu hoje (11/11). Não repetir o tema nos próximos dias.

### B2. 12:00 — cortes de podcast (vazio desde hoje)
- **Bruto:** `clientes/eduardo-schroeder/videos-brutos/podcast/<nome-do-episodio>/` — **pasta vazia hoje.**
- **Padrão:** GRADE-DIARIA.md, seção 12:00 (modelo "Corte de podcast ou conversa" do EDIT IA PRO): trechos que se sustentam sozinhos, opinião forte/história/contraste, gancho escrito no topo, legenda dinâmica, sem respiros.
- **Entrega:** (1) banco de cortes do episódio (início/fim, gancho, tema) em `entregas/clientes/eduardo-schroeder/videos/AAAA-MM-DD/podcast-banco-de-cortes.md`; (2) os **3 primeiros cortes** prontos.
- **Prazo:** banco de cortes em até **4 h** depois de o episódio chegar; 3 cortes até as **18h do mesmo dia** (ou do dia seguinte, se chegar à tarde).
- Legenda do post: copywriter/especialista-instagram com 1 pergunta simples; sem CTA de franquia até o funil estar definido.

## C. Depende do especialista-instagram (mineração) — prazo para não faltar

| O quê | Quantidade | Prazo da mineração | Prazo do editor | Para cobrir |
|---|---|---|---|---|
| Frases 06:00 + 18:00 | 14 (7 + 7), critério ≥ 1 mi views · ≥ 5 mil comentários · ≥ 130 mil compartilhamentos | **sáb 14/11** | gerar todas até **seg 16/11, 18h** (06h com `frase-sobre-video.py` sem `--video`; 18h com `--video` e bases de `videos-brutos/Videos bases para textos/`; músicas obrigatórias do horário) | 18/11 a 24/11 |
| Telas divididas 16:00 | ≥ 7 vídeos com trecho e gancho | **dom 15/11** | editar até **ter 17/11, 18h** no padrão novo | 20/11 a 26/11 |

## Ordem sugerida para o gerente-geral
1. **especialista-instagram** agora: mineração de frases (14) e telas (7), prazos acima.
2. **editor-de-video** agora: A1 (rápido). A2 só depois do OK do CEO.
3. **editor-de-video** assim que o CEO mandar material: B1 (carro) e B2 (podcast), nesta ordem de prioridade se chegarem juntos (o carro tem prazo mais próximo).
4. **copywriter** só se o CEO quiser legenda especial para os cortes de podcast.
