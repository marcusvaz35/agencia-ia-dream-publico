# Plano de edição — cortes do Eduardo (Joel Jota #226 e Podcast a Voz)
Data: 19/11/2026 · Cliente: Eduardo Schroeder (@schroedereduardo) · Pilares: empresário · negócios · Deus
Status: PLANO PRONTO, edição NÃO feita (o Edits, MCP `metapilot-native`, deu ECONNREFUSED). Nada postado.
Vídeo-base é de terceiros (direitos: CEO cuida). Crédito obrigatório na legenda: canal Joel Jota (JJ Podcast #226) e canal Podcast a Voz.

## Material pronto (disco interno, `~/Movies/agencia-podcast/`)
- `jj226/fonte.mp4` (1080p, 1h33m) e `voz/fonte.mp4` (1080p, 1h33m); transcrição completa (`trans.srt/json`), `cond.txt` (texto resumido por tempo), áudio 16 kHz.
- `words/*.words.json`: tempo por palavra de cada trecho escolhido (J1–J5, V1–V5).
- `jj226|voz/lab.npy` (qual câmera a cada 0,5 s) e `spk.npy` (quem fala a cada 1 s, estimado pela voz).
- `jj226/reacoes_cand.json` (candidatas) e o banco de reações abaixo, conferido por quadros.

## Quem é quem (FATO visual + transcrição)
- Eduardo Schroeder = óculos, cabelo grisalho penteado para trás (em ambos os vídeos).
- JJ #226: Joel Jota (tranças, óculos) é o apresentador; o outro convidado, de barba, é o Wilton Bezerra (sócio). Câmeras: close do Eduardo, close do Wilton, close do Joel, plano aberto dos 3, plateia.
- Podcast a Voz: apresentador = careca de barba, de terno (cenário laranja). Eduardo está na câmera lateral escura.

## Reações (tela dividida)
- **JJ #226: TEM.** O close do Joel só aparece em momentos de fala dele, mas há 9 trechos dele ouvindo calado (voz do Joel ausente na faixa, conferido por quadros):
  R-a 1308.8–1311.0 sorri e olha o convidado · R-b 1493.0–1497.5 anota no caderno, olhando para baixo · R-c 1747.8–1750.0 anota · R-d 4553.2–4555.5 sorri atento · R-e 5293.5–5296.0 sorri, concorda · R-f 5335.6–5337.5 baixa o olhar e levanta, atento · R-g 5398.5–5401.5 balança a cabeça · R-h 5480.0–5482.5 mão no queixo, sério, pensativo · R-i 5651.8–5653.0 APLAUDE (fecha o corte do infarto, natural, é logo depois da fala).
  Tempos em segundos do episódio. Cada reação 2–4,5 s: em split usar uma por vez, ou duas em sequência.
- **Podcast a Voz: NÃO TEM reação aproveitável.** A câmera do apresentador só liga quando ele fala. Nos planos abertos ele aparece pequeno e quase parado, e a fonte é 1080p (recorte ficaria granulado). Pela regra do CEO ("onde não houver, tela cheia"), os 4 cortes do Voz ficam em tela cheia, variando entre a câmera frontal e a lateral do Eduardo só em virada de frase. Se o CEO quiser forçar split, só recortando o apresentador do plano aberto (qualidade baixa): decisão dele.
- Emoção x reação: só uso reação que combina com a fala (sério na parte de fé, sorriso na parte leve). Nada que mude o sentido.

## CORTES — JOEL JOTA #226 (https://www.youtube.com/watch?v=X3RCyBME0F8)
Tempos = segundos do vídeo-fonte (mm:ss). Eduardo fala sozinho nesses trechos; falas do Joel/Wilton ficam fora.

### J1 · "Deus escreveu retinho" (Deus) — 5585.0–5650.0 · 65 s (teto 75 s, com respiros tirados cai para ~58 s)
- Gancho de fala (primeiros 3 s): "Em 36 anos, eu infartei. Meu coração resolveu parar de bater e eu caí morto nos braços da minha esposa." (5585.0–5595.1)
- Headline (caixa branca, ~5 s): "EU INFARTEI / E DEUS FALOU: / NÃO É AGORA"
- Narrativa: gancho → "Deus falou: não é agora, pode voltar" (5596.7–5601.7) → promessa de honrar o nome de Deus (5614.4–5626.5) → virada "Deus sempre escreveu retinho; nós é que resolvemos caminhar fora das linhas" (5638.8–5643.9) → conclusão "volta, caminha reto com Deus" (5645.9–5649.9).
- Cortar: pausa 5595.1–5596.7; 5601.7–5602.9 e 5607.9–5609.2 (respiros). Pular o preâmbulo (5555–5583) para abrir no impacto.
- Telas: tela cheia (close do Eduardo é a câmera o tempo todo, 5570–5650 sem troca). Split: R-h (pensativo) no "Deus falou assim: não, não é agora não" e R-i (aplausos, 5651.8–5653.0) no final. Fecha em cheia ou com a reação final.
- Legenda de destaque: INFARTEI · "não é agora" · retinho.
- Observação: o "36 anos" é como ele disse; se for conferir a idade com a FICHA, avisar antes de postar.

### J2 · "A cultura da minha empresa é Deus" (Deus + negócios) — ~65 s montado
- Gancho de fala: "Qual que é a cultura da sua empresa? É Deus. É Jesus Cristo." (2604.6–2610.5; começa em "qual que é...", cortar o "e toda essa cultura, eu gosto de dizer")
- Headline: "A CULTURA DA / MINHA EMPRESA / É DEUS"
- Montagem (emendas em fim de frase): 2604.6–2610.8 → 2628.5–2635.6 ("A Bíblia não é um livro religioso, é o livro da vida; não traia, não roube, não seja fiador") → 2635.6–2647.8 ("nós decidimos que a cultura era seguir um caminho reto de Deus") → 2670.5–2679.3 ("isso tentou ser mudado... quase deu errado") → 2679.3–2700.6 ("parou. Nossa cultura é Deus... quem quiser ficar, fique; quem não quiser...") e fecha em "a porta da rua é serventia da casa" (confirmar o fim da palavra em 2706–2708 com `-ml 1`; não está nos tempos acima).
- Telas: cheia por padrão. Alguns segundos têm câmeras de cobertura originais (plateia 2607.5–2610.5, outra câmera 2654.5–2657.5, plano com 2 convidados 2684.5–2691): usar como inserção só se não cobrir a palavra-chave; senão manter o close. Split: R-g (balança a cabeça) em "a Bíblia é o livro da vida" e R-h (sério) em "quase deu errado".
- Cuidado: a frase "sem cunho religioso" fica como está (não editar o sentido).

### J3 · "80% dos negócios do zero quebram" (negócios) — 730.2–784.3 · 54 s (+ gancho adiantado)
- Opção recomendada (gancho adiantado, só reordena uma frase inteira do próprio Eduardo): abrir com "80% dos negócios iniciados do zero quebram nos primeiros cinco anos" (≈758.3–764.2+, até 768.9 "...aguentar a etapa do teste"), depois voltar ao início do raciocínio 722.7 ("eu apresento isso toda semana...") e correr até 784.3 "vai ter que fechar", sem repetir a frase do 80%. Opção segura: contínuo 730.2–784.3 com a headline carregando o gancho.
- Headline: "80% DOS NEGÓCIOS / DO ZERO QUEBRAM / EM 5 ANOS"
- Dado: citado pelo Eduardo como "análise do Sebrae". FATO só como fala dele; conferir na fonte oficial antes de postar.
- Telas: cheia (câmera do Eduardo, com cobertura do Joel em 722.5–729.0 e 752–754.5 que é fala/escuta do Joel: usar R-b/R-c só como split curto no "treinamento de time, sistema, contratar" e R-d no fim). Fechar em cheia.

### J4 · "Franquia achando que é bilhete de loteria" (negócios, com humor) — 1300.2–1364.9 · 65 s
- Gancho de fala: "A segunda é o cara que compra a franquia achando que é bilhete de loteria premiado. Comprei, não preciso trabalhar." (1300.2–1312.9)
- Headline: "FRANQUIA NÃO É / BILHETE DE LOTERIA / PREMIADO"
- Narrativa: gancho → "pai que compra para o filho que não quer trabalhar" (1322.3–1334.7) → história da inauguração com o churrasco da faculdade (1341–1364.9, termina no "vai lá"). Tirar a pergunta do Joel antes (1299.4) e o "Altíssimo" depois (1381+).
- Telas: SPLIT NATURAL JÁ EXISTE no material: câmera do Joel sorrindo em 1308.8–1311.0 (R-a) enquanto o Eduardo diz "Comprei, não preciso trabalhar". Usar split aí e R-f (1341–1346) no "churrasco da faculdade". Resto cheia.

Reserva JJ: "Com 3 lojas ele põe R$ 1,2 mi por ano" (465–525; tem pergunta do Joel no meio, precisa tirar 521.7–526.2) · "treine o seu time" (1977–2018).

## CORTES — PODCAST A VOZ (https://www.youtube.com/watch?v=Vg8FjAp-gH0) — todos em TELA CHEIA (sem reação)
Eduardo fala sozinho; apresentador só pergunta antes.

### V1 · "A técnica é de Deus: a linha em branco no meu DRE" (Deus + negócios) — 1031.1–1083.3 · 52 s
- Gancho de fala: "Deus, cara. A técnica é dele. Eu tenho uma linha em branco na minha DRE." (1031.1–1039.6)
- Headline: "A TÉCNICA É DE DEUS: / A LINHA EM BRANCO / NO MEU DRE"
- Narrativa: gancho → "a linha de Deus é desse tamanho, de tamanho real" → "eu dou todo o meu esforço... mas deixo Deus fazer o melhor dele" (1066–1076) → conclusão "aquela dívida já começa a não parecer tão grande" (1083.3).
- Cortar respiros; cortar o "todo mundo, né, a planilha é desse tamanzinho" só se estiver pesando.

### V2 · "Deus me mandou fechar as brechas da empresa" (Deus + negócios) — 1083.4–1164.6 · 81 s (cortar ~6 s de miolo para ficar ≤ 75 s: 1106.7–1112.8 e a repetição "peguei o pra trás")
- Gancho de fala: "Eu recebi uma coisa muito forte de Deus: você precisa fechar brechas." (1083.4–1095.98)
- Headline: "DEUS FALOU: / FECHE AS BRECHAS / DA SUA EMPRESA"
- Narrativa: brechas = jeitinho no imposto e com funcionário → paga o que devia mesmo virando mais uma dívida (de 10 para +6 milhões) → "no ano de 2021 eu faço mais 281 franquias" (1154.6–1164.6). Números são fala dele: tratar como declaração do Eduardo, não prova. Conferir com a FICHA.

### V3 · "Dívida de R$ 10 mi virou R$ 22 mi... e 10 meses depois, meu avião" (Deus + negócios) — 1181.0–1229.0 · 48 s
- Gancho de fala (adiantado, é fala dele): "Eu saio de uma dívida de 10 milhões, mas era mais seis, e com os juros era vinte e dois. Casa penhorada." (1192.6–1201.1) → depois "Pra um ano depois, dez meses depois, eu ter meu próprio avião" (1215.96–1219.8) → "Olha só, como Deus mudou a história" (1220.3–1222.7).
  Opção segura (cronológica): abre em "Se eu tiver Deus, tá tudo certo pra mim" (1181.0) e vai até 1229.0. Recomendo a cronológica com a headline puxando o número.
- Headline: "DE R$ 22 MILHÕES / DE DÍVIDA AO / MEU PRÓPRIO AVIÃO"
- Cuidado: "avião próprio" e os valores são falas dele; legenda deve dizer "ele conta". Não prometer ganho a quem assiste.

### V4 · "O conceito base de franquia não é ter um bom produto" (negócios) — 1719.5–1771.1 · 52 s
- Gancho de fala: "O conceito base de franquia não é você ter um bom produto." (1725.6–1729.6, começa em 1719.5 "O conceito base de franquia, e isso aqui é importante...")
- Headline: "FRANQUIA NÃO É / SÓ TER UM BOM PRODUTO"
- Narrativa: obrigação = bom produto → segredo = ensinar o franqueado a vender (1733.9–1744.8) → exemplo da xícara (1747.2–1762.7) → "tudo numa empresa vem depois da venda" (1768.5–1771.1). Tirar "Entendeu a lógica? Então, ok" (1745.4–1747.2) e a pergunta do apresentador (1713.5).

### V5 · "Menos de R$ 1 mi de investimento, mais de R$ 100 mil por mês" (negócios) — ~1973.8–2021.5 · ~48 s
- Gancho de fala: "Eu tenho um franqueado: primeira loja 250 mil, segunda 180 mil, terceira 200 e poucos. Não deu um milhão." (1973.8–1987.7)
- Headline: "3 LOJAS, MENOS DE / R$ 1 MILHÃO INVESTIDO" 
- Narrativa: investimento → fatura R$ 5 mi/ano, margem líquida 30% → "mais de 100 mil por mês" → "esse cara é rico ou não?" → "rico com força" (fecha ~2021.5, antes do "entendi" do apresentador).
- Atenção: números de franqueado são declaração dele; pode ser lido como promessa de ganho. Só postar com o CEO conferindo e com legenda "caso real de um franqueado, resultado não garantido".
Reserva Voz: 2032–2058 (30 franqueados na ponta com prejuízo) para um corte "o que separa o top do prejuízo: trabalho".

## Padrão de edição comum (todos)
9:16 1080x1920 30 fps bt709 · enquadrado pelo rosto do Eduardo (sem logo do cenário cortado) · gancho de fala nos 1–3 s · headline caixa branca arredondada centralizada, texto preto negrito centralizado, ~5 s · legenda uma palavra por vez, branca negrito com sombra · nenhum respiro ≥ 0,2 s, emenda com ~0,12 s, folga ~0,22 s no fim das falas · sem "éééé/né/então" · voz em primeiro plano ~ −14 LUFS · 30–75 s · sem trilha nem efeitos (podcast) · marca "Cheirin Bão" · nomes: "Cheirin Bão" (a transcrição escreveu Xerimbão/Cheirinho Bom/Xerimbom, corrigir), "Schroeder".
No Edits: newProject → addMedia (trecho pré-cortado com ffmpeg) → setAspectRatio 9:16 + autoReframe → findPauses/trim/splitClip → splitScreen com a reação → generateCaptions + setCaptionStyle + editCaption → addText (headline) → loudness −14 → sampleFrames → export. Depois `portao.py` + versão leve < 9,5 MB + `video-pronto.mjs`.

## Legendas de Instagram (rascunho, nada postado)
Crédito em todas: "Vídeo-base: JJ Podcast #226 (canal Joel Jota)" ou "Vídeo-base: Podcast a Voz".
- J1: "Em 36 anos eu infartei. O que Deus me falou ali mudou tudo. Ele sempre escreveu retinho; nós é que caminhamos fora das linhas. Quem precisa ouvir isso hoje? Marca. #Deus #empresario" (hashtags a decidir com o `social-media`)
- J2: "Qual é a cultura da sua empresa? A nossa é Deus. E quando tentaram mudar, quase deu errado. Você sabe o que sustenta o seu negócio quando o mundo muda?"
- J3: "80% dos negócios do zero quebram, segundo ele. Franquia não elimina o trabalho, mas já vem com o teste feito. Você abriria do zero ou com um modelo pronto?"
- J4: "Franquia não é bilhete de loteria. Quem compra achando que não precisa trabalhar já nasce errando."
- V1: "Deus, cara. A técnica é dele. Tem uma linha em branco no meu DRE e é a de Deus."
- V2: "Deus me mandou fechar as brechas da empresa. Jeitinho no imposto, jeitinho com funcionário. Eu parei. O que isso mudou?"
- V3: "Dívida de R$ 22 milhões, casa penhorada, só uma moto. Dez meses depois... Foi a mão de Deus, ele conta."
- V4: "Franquia boa não é só produto bom. É saber ensinar o franqueado a vender."
- V5: "Três lojas, menos de R$ 1 mi investido. O caso real de um franqueado, segundo o Eduardo. Resultado não garantido: depende de trabalho."
