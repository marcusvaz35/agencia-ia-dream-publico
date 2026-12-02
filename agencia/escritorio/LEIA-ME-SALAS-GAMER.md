# Escritório 3D — Salas gamer (19/11/2026)

Padrão agora (layout com CORREDOR, 19/11/2026): DUAS colunas de salas (4 de cada lado, esquerda = oeste, direita = leste espelhada) voltadas para um corredor central de carpete com luminárias; a sala do Gerente fica no fundo (norte), ao final do corredor. Esquerda: Noa, Marina, Thiago, Gustavo. Direita: Lívia, Nunu, Armando, Fernando (as 4 primeiras do `ORDEM_FILEIRA` vão para a esquerda, as demais para a direita). Mais de 8 agentes: as colunas crescem sozinhas. Layout anterior (fileira única): `antigo/mundo-salas-antes-corredor.js`.

Texto original: fileira de 8 salinhas (uma por agente) no estilo do quarto isométrico `referencias/sala-gamer-isometrica.webp`, mais a sala maior do Gerente (TV grande do Segundo Cérebro) atrás da fileira. Código: `mundo-salas.js`.

## Planta antiga
`?planta=antiga` abre a planta da Fase 1 (`mundo.js`) com TODOS os agentes. Backups: `antigo/*-antes-salas-gamer.*`.

## Quem aparece
Lista em `agentes-visiveis.json` (campo `visiveis`). Para reativar um agente, acrescente o slug (nome do arquivo em `.claude/agents/`, sem .md) e recarregue. Agente reativado sem sala própria ganha uma sala extra no fim da fileira. `?todos` mostra todos uma vez. Nada em `.claude/agents/` foi apagado; ganchos e `eventos.jsonl` seguem iguais (eventos de ocultos só não aparecem na tela).

## Cores
Objeto `PALETAS` no topo de `mundo-salas.js` (parede, madeira, luz, tapete por agente). Ordem da fileira: `ORDEM_FILEIRA`. Decoração por função: `extras*` e `CONFIG` (telas e quadros). Sala do Gerente: `construirGerente()`.

## Câmera
Botões e teclas 1 a 9 e 0: Visão Geral, Gerente, e uma por sala. `?parado` e `?rapido` valem.

## Detalhes do corredor
- A coluna da direita é a mesma sala espelhada (textos das telas/quadros são desvirados no código). Medidas: constantes no topo de `mundo-salas.js` (`CORR` = meia largura do corredor, `GAPZ` = espaço entre salas, `GW/GD` = sala do gerente).
- Câmera padrão `dir` em `mundo-salas.js` (retorno do mundo): mais de cima para ver as duas colunas; paredes que dão as costas à câmera abaixam sozinhas.
- Agentes passeiam pelo corredor (nós `C0..`), janela/planta da própria sala, sala do gerente e salas dos outros.
- Plantas agora têm folhas em forma de coração e o tapete foi refeito sem costura.

## Limites
Passeios só entre salas pela calçada da frente; sem portas. Prints (só a cena 3D, sem etiquetas): `comparacao/salas-gamer-*.png` e, do layout com corredor, `comparacao/salas-gamer-corredor-*.png`.

## Desempenho — "mais leve" (20/11/2026, pedido do CEO: "está travando, tem como deixar mais leve?")
- **Peças fundidas:** materiais iguais viram um só; peças que só mudam de cor se juntam com a cor nos vértices; as peças presas
  nas paredes que abaixam são fundidas dentro do grupo de cada parede. Chamadas de desenho na vista geral: ~1.280 → ~425.
- **Luzes das salas:** a placa de vídeo pula a conta de uma luz quando o pixel está fora do alcance dela (resultado idêntico).
- **Chão de fora:** perto do prédio continua com luz/sombra; o resto usa uma cor pronta com o mesmo tom (calibrada dia e noite).
- **Sombra:** a do cenário é feita uma vez e refeita só quando uma parede abaixa; os personagens 3D usam sombra suave no chão.
- **Resolução:** até 1,5x na tela Retina (antes 2x). Qualidade automática: se ficar abaixo de ~45 fps, baixa sozinha até 1x.
- **URL:** `?alta` = como antes (2x, sombra viva dos personagens, desfoque dos painéis) · `?leve` = já começa em 1x.
- Backups: `antigo/*-antes-leve.*`. Comparações: `comparacao/leve-antes-*.png` e `leve-depois-*.png`.
