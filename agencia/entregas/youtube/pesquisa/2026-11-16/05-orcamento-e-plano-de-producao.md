# Orçamento (SÓ COTAÇÃO) e plano de produção
**Status:** Rascunho para o CEO. **Nada foi comprado, assinado, gerado ou gasto.** Preços em dólar (USD), lidos em 16/11/2026 nas páginas oficiais (leitura automática; confira na tela antes de pagar). Câmbio para reais: não consultado, então não converti.

## 1. Narração (ElevenLabs)
Fonte: https://elevenlabs.io/pricing (lida em 16/11/2026).
| Plano | USD/mês | Créditos/mês | Licença comercial |
|---|---|---|---|
| Free | 0 | 10.000 | NÃO (não serve para o canal) |
| Starter | 6 (1º mês 1) | 30.000 | sim |
| Creator | 22 (1º mês 11) | 121.000 | sim |
| Pro | 99 | 600.000 | sim |
| Scale | 299 | 1.800.000 | sim |
Regra (da página): modelo Multilingual v2 gasta 1 crédito por caractere. A página não informa a taxa do modelo v3.
**Conta (ESTIMATIVA):**
- EP-0001: 8.723 caracteres de narração. EP-0002: 7.690. (contados nos roteiros de hoje)
- Margem de 30% para refazer trechos ruins: EP-0001 ≈ 11.340; EP-0002 ≈ 10.000 créditos.
- Os 2 primeiros vídeos juntos ≈ 21.340 créditos → cabem no **Starter** (30.000): custo ≈ **US$ 6** (ou US$ 1 no primeiro mês, promoção da página).
- Vídeo médio de ~9.000 caracteres ×1,3 = ~11.700 créditos. No Creator (121.000): ~10 vídeos/mês → ≈ US$ 2,20 por vídeo. No Pro (600.000): ~51 vídeos → com 30 vídeos/mês (7 por semana), US$ 99 ÷ 30 ≈ **US$ 3,30 por vídeo**.
- Minuto extra (fora do plano), segundo a página: Starter ~US$ 0,20/min; Creator ~0,18; Pro ~0,17.
Se o CEO já tem conta ElevenLabs: o que importa é (1) o plano pago/licença comercial e (2) quantos créditos restam. Eu NÃO leio nem peço a chave; se for usar a API, ela vai para uma variável protegida que o CEO configura.
Alternativa grátis (qualidade menor, HIPÓTESE): voz local Kokoro pelo HyperFrames (`npx hyperframes tts`), sem custo; para um canal de suspense a voz da ElevenLabs deve prender mais; só testando para saber.

## 2. Imagens (~30 por vídeo)
Premissa: 30 imagens finais por vídeo; refazer 50% (ESTIMATIVA) → 45 gerações por vídeo.
| Opção | Preço oficial lido | Conta por vídeo (45 gerações) | Observação |
|---|---|---|---|
| Google Gemini 2.5 Flash Image ("Nano Banana"), API | US$ 0,039 por imagem (até 1024x1024); lote ou flex US$ 0,0195 (https://aistudio.google.com/docs/pricing) | 45 × 0,039 = **US$ 1,76** (lote: US$ 0,88) | A página marca o modelo como em descontinuação em 15/03/2027 e indica migrar para Gemini 3.1 Flash Lite Image (preço não lido). Não serve para planejar o ano todo. |
| OpenAI gpt-image-1, API | 1024x1536: baixa US$ 0,016 · média US$ 0,063 · alta US$ 0,25 (https://developers.openai.com/api/docs/models/gpt-image-1) | média: 45 × 0,063 = **US$ 2,84**; baixa: US$ 0,72; alta: US$ 11,25 | A página em japonês indica descontinuado; o gpt-image-1.5 (1536x1024: baixa 0,013 / média 0,05 / alta 0,20) também aparece como "Deprecated". Preço do modelo atual não lido. Confirmar o modelo vigente antes de assinar. |
| FLUX local (mflux, pelo media-use do projeto) | US$ 0 de uso; custo é tempo e memória do Mac | US$ 0 | NÃO está instalado no Mac (checado: comando não existe). Exige instalar, baixar modelo (vários GB, precisa de OK) e RAM suficiente; velocidade desconhecida. |
| HeyGen / HyperFrames (media-use `generate`) | preço não consultado (a regra da skill é não repassar estimativa de créditos) | não estimado | É o caminho que o projeto já usa; exige `npx hyperframes auth login` (o CEO digita). O gasto é em créditos dele; só com OK. |
Observação: a página da Black Forest Labs (FLUX API) diz 1 crédito = US$ 0,01, mas a tabela de preços veio em branco; não cotei.
**Clipes animados pontuais** (3 a 5 por vídeo no plano inicial): não cotados (gerador de vídeo ainda não escolhido). Os movimentos de zoom/panorâmica/parallax saem de graça na montagem.

## 3. Montagem e áudio
FFmpeg + HyperFrames local, trilha/efeitos da biblioteca do projeto (real-sfx, sem síntese): **US$ 0** de licença. Trilha licenciada: usar só biblioteca livre/da conta, nada pago sem OK.

## 4. Total por vídeo (ESTIMATIVA)
- Faixa baixa: narração ~US$ 2,20 (Creator) + imagens US$ 0,88 a 1,76 = **≈ US$ 3 a 4**.
- Faixa média: narração US$ 3,30 (Pro, 30 vídeos/mês) + imagens US$ 2,84 = **≈ US$ 6**.
- Mês com 30 vídeos (7 por semana): Pro US$ 99 + imagens US$ 53 a 85 = **≈ US$ 150 a 185 por mês**, sem clipes de vídeo, sem trilha paga, sem hospedagem/n8n.
- Primeiros 2 vídeos (Starter + imagens): ≈ US$ 6 + US$ 3,5 a 5,7 = **≈ US$ 10 a 12 no total**.
Limites desta conta: preços podem mudar; contagem de caracteres é do texto ainda não aprovado; taxa de refazer é suposição; não inclui imposto/IOF nem câmbio.

## 5. Plano de produção (ordem e o que precisa de OK)
| # | Etapa | Gasto | Precisa do OK do CEO? |
|---|---|---|---|
| 1 | CEO lê e aprova o texto do EP-0001 (e pede ajustes) | 0 | SIM (aprovar o roteiro) |
| 2 | Escolher a voz do canal e o plano ElevenLabs | 0 | SIM (voz, plano) |
| 3 | Teste de voz de 30 s do início do EP-0001 (≈ 500 caracteres) | ~500 créditos | SIM (primeiro gasto) |
| 4 | Narração completa em blocos, checagem de pronúncia, refazer trechos | ~11.340 créditos | SIM (depois do teste aprovado) |
| 5 | Bíblia visual (personagens/ambientes) + 3 imagens-teste do estilo | ~0 a US$ 0,30 | SIM (escolha do gerador e do estilo) |
| 6 | ~30 imagens do EP-0001 | US$ 1 a 3 | SIM |
| 7 | Montagem local: SRT, trilha licenciada, mix −14 LUFS (edição pelo editor-de-video / HyperFrames) | 0 | não (só usa o que já foi aprovado) |
| 8 | Thumbnail final (web-designer): 3 propostas, CEO escolhe | 0 a pouco | SIM (escolha) |
| 9 | Pacote de publicação (título, descrição, capítulos, tags, SRT, aviso sintético, data/hora sugerida) | 0 | SIM (aprovação final do vídeo) |
| 10 | CEO sobe e agenda no canal (eu NÃO subo nem agendo) | 0 | é o CEO quem faz |
EP-0002 repete as etapas 1 a 10 em seguida (texto já escrito, aguardando aprovação).

## 6. Perguntas para o CEO
1. **Voz:** que tipo de voz quer para o canal (masculina grave e calma / feminina / outra)? Posso listar 3 candidatas da biblioteca oficial da ElevenLabs com amostra, sem clonar voz de ninguém.
2. **Conta:** a conta ElevenLabs que você já tem é paga (Starter ou maior, com licença comercial)? E já tem conta no gerador de imagens que quer usar? Eu NÃO preciso de chave agora; só dizer qual é o plano.
3. **Gerador de imagens:** prefere (a) o que o projeto já usa (HeyGen/HyperFrames, exige o seu login), (b) o API do Google ou da OpenAI (mais barato por imagem, mas modelos em troca de versão), ou (c) FLUX local grátis (precisa de instalação e download)?
4. **Teto de gasto:** posso propor teto de US$ 15 para os 2 primeiros vídeos (ESTIMATIVA acima: US$ 10 a 12)?
