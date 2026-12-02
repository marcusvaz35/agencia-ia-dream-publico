# Ideia guardada: sala online da Agência (01/12/2026)
**Situação:** guardada pelo CEO. Nada construído, nada contratado.

## A ideia em uma frase
Uma sala virtual em que as pessoas que já trabalham com a Agência conectam os próprios agentes: o boneco aparece trabalhando de verdade, com bate-papo e voz, mas o trabalho e o conhecimento ficam no computador e no Claude de cada um.

## Por que existe
Hoje os agentes trabalham só com o conhecimento do CEO. Para ter resultados diferentes, é preciso juntar conhecimentos de pessoas diferentes, sem que ninguém precise entregar o próprio método.

## Como funcionaria
1. Entrada por convite; a pessoa escolhe nome, boneco e mesa.
2. Um conector pequeno no computador avisa só o estado: livre, trabalhando, etapa 2 de 5, esperando aprovação, pronto.
3. O boneco senta e trabalha na tela de todos, com a barra enchendo.
4. Chat de texto e de voz (geral, mesa de reunião, a dois), sem gravação.
5. Mural de pedidos: publica, alguém pega, a entrega volta por ali. Função "mesmo pedido, três cabeças".

**Nunca passa pela sala:** o que a pessoa pediu ao agente, a resposta, os arquivos e a memória. (O gancho atual, `escritorio/hook.mjs`, guarda até 140 letras do pedido; o conector da sala tem que ser outro.)

## Cuidados
- Pagar pela entrega, não pela presença.
- Não virar ponto eletrônico (risco de vínculo de trabalho; ver com advogado).
- Dinheiro de terceiros nunca passa pela conta do CEO: divisão automática por empresa de pagamento.
- Sem nome nem logo do Claude no produto.
- Estado automático depende do Claude Code; quem usa o Claude pelo site muda por botão.

## Etapas (ESTIMATIVA)
| Etapa | O quê | Prazo |
|---|---|---|
| 1 | sala, bonecos, estado ao vivo e chat de texto, com o CEO e 2 pessoas | 2 a 4 dias |
| 2 | voz e mural | mais 3 a 5 dias |
| 3 | "mesmo pedido, três cabeças" e boneco personalizado | depois de uma semana de uso real |

Pode começar só no Mac do CEO, pela rede privada (Tailscale). Servidor online só com custo mostrado e OK.

## O que já temos
Escritório 3D, bonecos, barra de progresso, balão, nomes, estado ao vivo.

## Para retomar, responder
1. Quantas pessoas?
2. Mac ou Windows?
3. Claude Code ou Claude pelo site?
