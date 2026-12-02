# Máquina Cheirin Bão Autosserviço (Eduardo, 24/11/2026)

**Pedido do CEO:** "edita esse vídeo bem editado, mas precisa que saia rápido; o segundo vídeo é para fazer tela dividida quando ele fala 'tá vendo esse sistema aqui'".

## Material
- `bruto/auto-servico-maquinas.mp4`: 3:36, 1080x1920, 30 fps. Cópia do arquivo do CEO, e o original não foi mexido.
- `bruto/sistema.mp4`: 27 s de gravação de tela do portal do franqueado (crm.autosservico.cheirinbao.com.br).

## Decisões
- **Gancho:** gancho frio com a fala do próprio Edu, "Sabe o café da garrafa ali? Esse café não vai existir mais", e a caixa branca "O CAFÉ DA GARRAFA VAI ACABAR".
  - Família: inimigo comum com contradição de crença.
  - Alternativas: abrir direto em "Você que acabou de chegar aqui…", com a caixa "COMO FUNCIONA A MÁQUINA"; ou abrir em "Essa é a máquina que já está dominando o Brasil".
- **Corte:**
  - silêncios de 0,28 s ou mais medidos na onda, deixando cerca de 0,12 s na emenda;
  - saiu o gaguejo "oferta a máquina," e ficou "oferece a máquina";
  - duração final: 3:30.
- **Câmera:** zoom parado alternado entre 1,0 e 1,1 em cada emenda, e aproximação de 1,2 em 5 frases de ênfase. Sem pan.
- **Tela dividida:**
  - O Edu aponta para baixo quando diz "esse sistema que está aqui embaixo". Por isso ele fica em cima, num recorte fixo sem escala, e o portal fica embaixo.
  - O portal entra como print do começo da gravação, porque o resto da gravação mostra score "atenção", cobrança atrasada e cliente em risco, o que não ajuda a venda. O nome do franqueado está borrado.
  - O print aproxima em "1 máquina rodando e R$ 411 de comissão" e circula o R$ 411.
  - A conta do Edu aparece em cartões, marcada como simulação: média de R$ 500, 30 × R$ 500 = R$ 15 mil, e até R$ 14 mil depois do imposto.
- **Cartões:** só com o que ele fala. Ficaram de fora como arte "20%", "lucro", "maior rede" e "melhor do mundo", que aparecem apenas na legenda falada.
- **Som:**
  - efeitos só da pasta do CEO, no jeito dele: um em cada elemento que entra;
  - `beep-nextel` em "+1 MILHÃO" e em "R$ 411";
  - `riser-1` na abertura e na tela dividida;
  - mix a -14 LUFS.
- **Fonte e cores:** Montserrat, café-escuro #120D0A e amarelo #FFC22E, a identidade dos anúncios Cheirin Bão.

## Como refazer
`uv run --directory ~/.claude/skills/editor-video python _CLAUDE/montar.py plano|base|html|som|render|final`
