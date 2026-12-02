# Máquina das 4:00 — a agência trabalha sozinha e entrega o vídeo no celular
**Status:** PLANO para aprovação do CEO (nada construído ainda). Pedido do CEO em 12/11/2026, a partir do vídeo de referência "Máquina de Edição IA".

## A ideia (palavras do CEO)
Todo dia às 4:00 a agência começa sozinha. Quando o CEO acorda, o vídeo está pronto no celular dele e ele só aprova. Sem ligar a câmera, sem abrir editor.

## Linha do tempo da madrugada
| Hora | Etapa | Quem faz | Já temos? |
|---|---|---|---|
| 04:00 | Acordar a agência (agendador) | tarefa agendada | 🔧 criar (o Mac precisa estar ligado) |
| 04:05 | Buscar os 30 reels mais virais do nicho (últimos 30 dias) | especialista-instagram | ✅ mineração existe (somente leitura, com limite 429) |
| 04:30 | Comparar views e comentários e escolher os melhores | especialista-instagram | ✅ critério já definido |
| 04:45 | Baixar os vídeos e transcrever palavra por palavra | editor-de-video | ✅ transcrição no EDIT IA PRO; 🔧 download automático |
| 05:00 | Desmontar a estrutura (gancho, problema, virada, chamada) | copywriter | ✅ método existe |
| 05:15 | Escrever o roteiro novo no estilo do CEO, gancho no 1º segundo | copywriter | ✅ |
| 05:30 | Narração com a voz do CEO | — | 💲 clonagem de voz (serviço pago; exige amostras e OK do CEO) |
| 05:45 | Cenas em 3D + legenda palavra por palavra | editor-de-video | 🔧 criar o molde 3D (HyperFrames/three.js); ✅ legenda |
| 06:30 | Efeitos sonoros, volume (~ -14 LUFS) | editor-de-video | ✅ ferramentas existem |
| 06:45 | Conferir o vídeo quadro por quadro (portão de qualidade) | editor-de-video | ✅ |
| 07:00 | Enviar ao celular do CEO | — | 🔧 definir canal (Drive + aviso, e-mail ou WhatsApp) |
| Depois | CEO aprova no celular; só então agenda/posta | social-media | ✅ regra "nada vai ao ar sem OK" |

## O que precisa de decisão do CEO
1. **Qual conteúdo/perfil** (o do Eduardo, o da própria agência ou o do CEO)? Define o nicho dos 30 reels e o estilo do roteiro.
2. **Voz:** clonar a voz do CEO (pago, precisa de gravações dele) ou começar com os trechos reais gravados.
3. **Canal para receber no celular:** pasta no Google Drive + aviso, e-mail para ele mesmo, ou outro.
4. **Começar pela Fase 1** (um comando que faz tudo, disparado por ele) antes de ligar o agendador das 4:00.

## Fases propostas
- **Fase 1:** pipeline de 1 comando (busca → roteiro → vídeo → entrega), com protótipo de 15 s do estilo 3D para aprovar.
- **Fase 2:** voz e entrega no celular.
- **Fase 3:** agendar às 4:00 e auditar a madrugada por uma semana.

## Riscos e limites (honestos)
- O Mac precisa estar ligado e com o Instagram logado às 4:00; o Instagram limita leituras seguidas (erro 429), então a busca é em lotes.
- Estrutura de reels de terceiros: usar só como referência de estrutura; roteiro e visual nossos.
- Voz clonada e IA generativa paga só com OK explícito do CEO (regra da agência).
- Nada é postado automaticamente: o CEO aprova.
