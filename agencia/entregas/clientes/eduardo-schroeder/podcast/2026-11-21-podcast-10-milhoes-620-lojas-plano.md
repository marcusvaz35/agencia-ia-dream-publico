# Plano de edição — 5 cortes do Edu (podcast "De R$ 10 milhões em dívidas a +620 franquias")
Data: 21/11/2026 · Cliente: Eduardo Schroeder (@schroedereduardo) · Horário: 12:00 (corte de podcast) · Pilares: empresário e Deus
Fonte: https://www.youtube.com/watch?v=VfWndsNuxVQ (canal Hendel Favarin, 18/08/2026, 33:34). Vídeo de terceiros: direitos e crédito com o CEO.
Status: 5 cortes RENDERIZADOS (tela dividida com reação), portão de qualidade PASSOU nos 5 (−14 LUFS, pico ≤ −2 dBTP, sem respiro ≥ 0,25 s, texto na zona segura), enviados ao Topaz e à lista PARA-APROVAR. Aguardando OK do CEO. Nada postado nem agendado.
Projeto: `entregas/clientes/eduardo-schroeder/videos/2026-11-21/podcast-10-milhoes-dividas-620-lojas/` (Brutos, Cortes, planos, _CLAUDE).

## Como foi feito
- Motor: Edits (MCP `metapilot-native`) FORA nesta sessão (ECONNREFUSED). Usado o caminho dos cortes com reação de 17–18/11: cópia ajustada de `ferramentas/podcast-reacao.py` em `_CLAUDE/scripts/podcast-reacao-ep.py` (o original não foi alterado).
- Ajustes desta cópia: enquadramento pelo ROSTO medido (detector YuNet) em cada pedaço, trocando sozinho a cada corte de câmera do episódio; emendas medidas na onda do áudio; reação corre contínua por baixo da fala; tela cheia nunca desce sobre a faixa com o nome do apresentador que o vídeo original queima de ~4 em ~4 min; trechos de 4 quadros que caíam num close do apresentador viram congelamento do quadro do Eduardo.
- Transcrição: whisper large-v3-turbo no episódio todo + retranscrição das janelas usadas (tempo por palavra mais preciso). Quem é quem: conferido por quadros (Eduardo = óculos, à esquerda; apresentador = à direita, de azul-marinho).
- Padrão aplicado: alterna CHEIA (Eduardo) e DIVIDIDA (Eduardo em cima, apresentador reagindo embaixo), ~40–47% dividido, começa dividido com o gancho, termina em cheia; gancho 0–2,6 s em faixas brancas por linha, texto preto Avenir Next Heavy alinhado à esquerda, logo abaixo da divisão (y 980–1223, dentro da zona y 269–1248); legenda Playfair branca 2–4 palavras; só a voz do Eduardo; 1080x1920, 30 fps, bt709, −14 LUFS, pico ≤ −2 dBTP. Sem trilha e sem efeitos (regra de podcast).

## Banco de reações (apresentador calado, boca fechada, conferido em folhas de 0,5 s)
| tempo no episódio | tipo | usado em |
|---|---|---|
| 1003,0–1007,9 | sorriso leve, atento | C1, C2 |
| 1012,0–1016,9 | atento, sério | C1 (gancho), C5 (gancho) |
| 1049,0–1054,6 | atento | C1, C3 |
| 1186,0–1192,5 | atento, olhando o Edu | C1, C4 |
| 1224,0–1227,9 | sorrindo, impressionado | C1 (281/283/277 lojas) |
| 1319,5–1326,1 | sorriso leve | C2 (Ironman, ganha dinheiro) |
| 1338,0–1345,5 | sério | C1, C4 |
| 1352,0–1356,0 | sério | C2 (gancho) |
| 1397,0–1406,0 | sério | C2, C5 |
| 1410,0–1420,0 | sério | C1, C3, C5 |
| 519,0–526,0 | atento | C3 (gancho) |
| 1585,0–1595,0 | atento | C2, C3, C5 |
| 1600,5–1606,9 | atento, sério | C4 (gancho), C5 |
Descartados: 1240–1243,5 (boca mexendo), 1223–1223,5 (risada aberta), 1356,5–1357,5 (boca aberta de susto), 1627–1631 (gargalhada — não combina com fala séria), inserções de escritório sem pessoas (470, 987, 1571, 1595, 1644).

## CORTE 1 · "Eu devia 10 milhões e entreguei a empresa pra Jesus" (Deus + empresário) — o mais forte
- Duração 86,7 s · episódio 16:09–16:58 + 19:56–21:06 · 6 blocos divididos, 7 reações.
- Gancho (fala, cold open, 16:32): "Em 2020 eu devia 10 milhões de reais, a gente tava literalmente quebrado…" · Texto: **Eu devia 10 milhões / e entreguei a / empresa pra Jesus**.
- Arco: gancho → "a melhor decisão… foi entregar a nossa empresa pra Jesus" → "a cultura da sua empresa é Deus" → "Ele me enfraqueceu… sempre teve a mão dele em mim" → "entrego literalmente… Jesus, é do Senhor" → virada: "eu tinha 80 lojas… de outubro a dezembro vendo mais 80… dobrar a rede em dois meses" → "2021 mais 281, 2022 283, 2023 277" → "Explodiu… Escola do Franchising, mais de 100 franqueadoras em menos de um ano" → "tem como explicar? Não tem" → lição: "eu faço o possível… se a nossa mão não for até onde ela alcança, Deus não consegue estender a mão dele" → fecho: "Moisés… tinha como abrir o mar se não tivesse ido até a beira? Ele não tinha" (cheia).
- Reordenação: só o gancho (frase do próprio trecho, Caminho B). Resto em ordem. Cortado: perguntas e "que legal/absurdo/que beleza" do apresentador, repetições ("mais 281 lojas", "ele é tudo no meu negócio"), "acendi as luzes" (fala pouco clara).
- Números: todos ditos por ele (10 mi, 80, +80, 281, 283, 277, +100 franqueadoras).

## CORTE 2 · "Eu ouvi duas vezes a voz de Deus" (Deus)
- Duração 66,9 s · episódio 21:59–24:14 + 25:50–26:05 · 5 blocos divididos, 5 reações.
- Gancho (cold open, 25:50): "eu ouvi por duas vezes a voz audível de Deus no meu ouvido" · Texto: **Eu ouvi duas vezes / a voz de Deus / no meu ouvido**.
- Arco: "achei que eu era bom demais… não precisa de nada nem ninguém" → "emagreci 30 quilos, Ironman, ganha dinheiro" → domingo, dor no estômago, no peito, "eu caio no chão… era o meu coração" → esposa: "você tá infartando" → ambulância, apaga, 1ª voz: "meu filho, fique em paz… da sua boca só sai a minha palavra" (cheia) → "não entendi… veio a voz de novo… entendi que era Deus" → operei, UTI → 2ª voz: "quanto mais alto você me colocar, mais alto eu te coloco" → fecho: "todos os dias quando eu acordo, eu coloco Deus mais alto do que eu" (cheia).

## CORTE 3 · "Comprou franquia pra não trabalhar? Vai dar errado" (empresário / franquia)
- Duração 66,8 s · episódio 7:28–8:52 · 4 blocos divididos, 4 reações.
- Gancho: abre em ordem, "O franchising no Brasil recebeu… uma conotação errada… comprei uma franquia, resolvi minha vida, não preciso trabalhar" · Texto: **Comprou franquia / pra não trabalhar? / Vai dar errado.**
- Arco: a cultura errada → "quem compra com essa expectativa vai se frustrar e vai dar errado" → "o cara que fala: eu me tornei um empresário… vou trabalhar mais que todo mundo" → "estudei os meus 10 últimos e os 10 primeiros… a rotina de um e de outro" → "o de baixo espera alguém fazer por ele" → fecho: "os caras do topo me puxam… me exigem ser melhor como franqueador" (cheia).
- Cortado: a fala do apresentador ("zerou o game", "24 horas pro dia"). Faixa com nome queimada em 8:25–8:27 evitada no enquadramento.

## CORTE 4 · "Aqui não tem jeitinho" (empresário + Deus)
- Duração 42,6 s · episódio 16:50–18:12 · 3 blocos divididos, 3 reações.
- Gancho (cold open, 18:04): "aqui não tem jeitinho. Aqui não tem impostozinho feito pela metade" · Texto: **Aqui não tem jeitinho, / nem impostozinho / feito pela metade**.
- Arco: "entrego o meu negócio nas mãos de Deus… uma palavra veio: coloca a sua empresa dentro de princípios" → "O que impacta? Princípios… a Bíblia não é um livro religioso, é o manual da vida" → "não engana, não minta, não rouba, não traia… faça com excelência" → "honre quem merece honra… atenção às desobediências" → fecho: "eu fechei brechas na empresa… porque o inimigo entra na brecha" (cheia; o gancho volta aqui com contexto).
- Observação: os 2 s de "entrego o meu negócio nas mãos de Deus" também estão no Corte 1.

## CORTE 5 · "Isso aqui a medicina não explica" (Deus / testemunho)
- Duração 71,5 s · episódio 24:21–27:47 · 5 blocos divididos, 5 reações.
- Gancho (cold open, 27:40): "Ele chamou a gente no consultório e falou: olha, isso aqui a medicina não explica" · Texto: **O médico falou: / isso aqui a medicina / não explica**.
- Arco: "você tem uma doença grave… rara… sua vida não vai ser mais a mesma… o esporte acabou" → doença no rim e no fígado → "um ano consultando todos os médicos… daqui é só uma hemodiálise" → "minha esposa ajoelhou e orou todos os dias" → "não vou mais fazer exame, vou viver o quanto Deus me permitir" → exame novo: "não tinha absolutamente nada" → "fomos pro hospital… revirou de novo" → fecho: "isso aqui a medicina não explica. Você agora está curado. Vai viver sua vida" (cheia).
- Cuidado: é testemunho dele. Legenda sem promessa de cura.

## Ficou de fora (e por quê)
- "A teoria do público-alvo: mulheres 35+, café na taça" (10:21–11:51): bom de negócio, mas menos impactante que os 5; fica para a próxima rodada.
- "Pai alcoólatra largou o álcool / só mais 24 horas" (25:00–25:38): forte, mas curto e dependente do Corte 2; pode virar corte próprio de ~40 s.
- "O sucesso que não for intencional jamais vai ser acidental" (30:04–30:34): < 30 s depois de tirar as falas do apresentador e cita um cantor ("música feia"), risco de tom.
- "As nossas atitudes fazem parte do milagre / jogar a rede" (21:05–21:33): é fala do APRESENTADOR (conferido na imagem), não do Edu.
- Abertura do episódio (0:00–0:45): tem legenda amarela queimada no vídeo original.

## Legendas de Instagram (rascunho, uma chamada só, nada postado)
1. Em 2020 eu devia 10 milhões de reais. A gente estava literalmente quebrado. A melhor decisão que tomamos foi entregar a empresa pra Jesus e fazer a nossa parte até onde a nossa mão alcança. Comenta AMÉM se você acredita que Deus entra com o impossível.
2. Eu ouvi duas vezes a voz de Deus. A primeira, caído no chão de casa, com o coração parando. A segunda, numa UTI: "quanto mais alto você me colocar, mais alto eu te coloco". Manda pra alguém que precisa ouvir isso hoje.
3. Comprar franquia não é comprar uma vida sem trabalho. Quem entra esperando alguém fazer por ele se frustra. Quem entra como empresário puxa a marca pra cima. Manda pra quem está pensando em abrir uma franquia.
4. Aqui não tem jeitinho. Nem imposto feito pela metade. Coloquei a empresa dentro de princípios e fui fechando cada brecha, porque o inimigo entra na brecha. Salva pra lembrar disso na hora da tentação do atalho.
5. Um ano de exames piorando. "Daqui é só hemodiálise." Minha esposa ajoelhou e orou todos os dias. E o médico disse: "isso aqui a medicina não explica". Esse é o meu testemunho. Comenta GLÓRIA A DEUS.
- Crédito sugerido em todas (a confirmar com o CEO): "Trecho da entrevista no canal do Hendel Favarin, no YouTube."

## Pendências para o CEO
1. Direitos: o episódio é do canal Hendel Favarin. Confirmar autorização e o crédito na legenda.
2. O título do YouTube chama o Edu de "Eduardo Herrera"; no episódio ele mesmo diz o nome verdadeiro (Schroeder). Nenhum nome vai na tela.
3. Corte 5 é testemunho de cura (saúde): o CEO decide se posta e com qual texto.
4. Números: todos ditos pelo Edu no episódio; o "600" do faturamento (início do episódio) NÃO foi usado (a transcrição ficou ambígua).
5. Qualidade de imagem: a fonte é 1080p do YouTube recortada para vertical (zoom de 1,6x a 2,4x): fica um pouco mais macia que um corte de câmera própria. O Topaz roda em cima (regra de 20/11).
