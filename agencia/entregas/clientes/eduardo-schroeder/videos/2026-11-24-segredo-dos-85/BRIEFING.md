# O segredo dos 85% do sucesso profissional (Eduardo, 24/11/2026)

**Pedido do CEO:** "edita esse vídeo bem editado seguindo a referência; a tela dividida pode ser exemplos do que ele está falando; use os efeitos que já te indiquei".

## Material
- `bruto/segredo-dos-85.mp4`: 1:25, 1080x1920, 25 fps, com o Edu sentado falando para a câmera.
- `bruto/referencia-o-mil-e-deus.mp4`: a referência, um corte do Edu em podcast com 1:31.

## O que a referência tem e como entrou
- **Gancho frio:** a referência abre com a frase forte, que volta depois. Aqui o vídeo abre com "As oportunidades raramente aparecem isoladas. Elas chegam através de pessoas."
  - Família: verdade forte com curiosidade.
  - Alternativas: abrir direto em "Conselho que você nunca pediu…", ou em "Competência técnica sozinha não garante sucesso".
- **Tela cheia aproximada, alternada com tela dividida:** a tela cheia alterna zoom 1,0 e 1,18 em cada emenda, com aproximação de 1,3 em "ninguém ensina isso na escola" e em "não possam aprender".
- **Legenda:** Helvetica branca, até 3 palavras. A palavra acende quando é falada e as próximas ficam em cinza.
- **Letreiro estilizado:** a referência tem "o 1000" em branco itálico e "é Deus" em azul. Aqui ficou assim:
  - "85%" em branco itálico e "se relacionar" em azul pincel;
  - no gancho, "através de" e "pessoas".
- **Tela dividida com exemplos:** o Edu fica em cima, num recorte fixo; embaixo vai o exemplo do que ele fala, no estilo editorial de dados (papel, Anton bordô, Playfair itálico, caneta vermelha):
  1. "competência TÉCNICA", riscada em "sozinha não garante sucesso";
  2. PESQUISA, "frequentemente atribuída a" CARNEGIE e HARVARD;
  3. as barras 85% e 15%, com a caneta circulando os 15%;
  4. o que a escola ensina (matemática, português, história, habilidades técnicas) e o que quase ninguém ensina (relacionamentos, conexões, networking);
  5. "você não vende apenas" PRODUTOS e SERVIÇOS, depois "você vende" IDEIAS, CONFIANÇA, CREDIBILIDADE e CONEXÃO, com CONEXÃO circulada;
  6. NETWORKING "não é simplesmente" CONHECER PESSOAS, riscado, e depois "é aprender a construir" RELACIONAMENTOS, que abrem portas, geram oportunidades e impulsionam a trajetória.
- **Som:**
  - efeitos só da pasta do CEO, um em cada elemento que entra;
  - `beep-nextel` em "pessoas" (gancho) e em "85%";
  - `riser-1` na abertura e em "quase ninguém ensina";
  - mix a -14 LUFS e sem trilha.

## Regras respeitadas
- O número aparece sempre com "frequentemente atribuída", como ele fala.
- Nenhum dado foi inventado.
- Cada exemplo mostra literalmente o que ele diz.

## Como refazer
`uv run --directory ~/.claude/skills/editor-video python _CLAUDE/montar.py plano|base|html|som|render|final`
