# React do Edu em tela dividida (processo do CEO, 28/11/2026)

Todo vídeo minerado para react vira um vídeo em 3 partes:

1. **Gancho do Edu, JÁ em tela dividida** (~2–3 s): o 1º quadro do minerado fica congelado em cima e o Edu fala o gancho embaixo (correção do CEO, 28/11/2026). A frase é a do vídeo de ganchos que mais combina com o contexto do minerado.
2. **Tela dividida:** o minerado na metade de cima (1080x960) e a reação do Edu embaixo. O áudio é só o do minerado.
3. **CTA do Edu**, em tela cheia (~4 s): "Deixe seu comentário e segue se você gosta desse tipo de conteúdo."

## Legenda (regra do CEO, 29/11/2026)
- O gancho e o CTA do Edu SEMPRE levam legenda: uma palavra por vez, branca, em negrito, com sombra (mesmo estilo do vídeo do carro).
  - No gancho, fica na emenda, acima da cabeça dele (y≈1010). No CTA, fica no peito (y≈1230).
- No minerado, a legenda só entra ONDE ELE NÃO TEM legenda queimada. Se ele não tem legenda nenhuma, entra no vídeo inteiro.
  - No plano: `"minerado_sem_legenda": []` (tem legenda em tudo), `"todo"` (não tem nenhuma) ou `[[a,b], ...]` (trechos sem legenda, em segundos do minerado original).
  - A legenda do minerado fica na parte de baixo da metade de cima (y≈870).
  - Conferir a grafia, porque o Whisper erra nome e gíria.

## Base fixa (não apagar, não mover): `base/`
- `1-ganchos-edu.mp4`: 63 ganchos falados, 2:55, 25 fps. Os tempos de cada frase estão em `ganchos.json`.
  - Os tempos vêm do Whisper; a ferramenta aperta as pontas pela onda.
- `2-reacao-edu.mp4`: reação sem fala, 40,5 s. O topo tem uma faixa preta (até y=732), por isso o recorte começa em y=940, com aproximação de 1,15, para o Edu ficar do mesmo tamanho do gancho.
  - Se o minerado for maior que 40 s, a reação volta ao começo com fusão de 0,5 s.
- `3-cta-edu.mp4`: CTA de 5,7 s.
- Originais do CEO: `~/Downloads/O que quase ninguém está falando sobre negócios_1080p.mp4`, `~/Desktop/react.mp4` e `~/Downloads/Comenta e segue para mais conteúdo_1080p.mp4`.

## Mineração para estes reacts (regras do CEO)
- **Temas:** empreender, empresa, Deus, liderança e vídeos que fazem refletir.
- **NÃO pegar meme.** Também ficam de fora humor solto, política e "fique rico".
- **Critério:** ≥ 1 mi de views, ≥ 40 mil curtidas e ≥ 20 mil compartilhamentos.
  - Só conteúdo brasileiro, pessoas diferentes e sem gente muito famosa.
  - Ler os comentários antes de escolher.
- **Minerado que já é tela dividida:** é preciso aparecer TODAS as imagens dele. Use `"topo": {"modo": "inteiro"}`: o 9:16 inteiro (540x960) no centro, com o próprio vídeo desfocado dos lados.
  - Se ficar pequeno demais, teste o `encaixe` só na parte que importa, ou fale com o CEO.
- **Download:** o minerado só é baixado (yt-dlp, mp4 1080x1920) depois que o CEO aprova aquele vídeo ou aquele lote.
  - Guardar em `testes/<data>-<tema>/_fonte/minerado.mp4`, ou na pasta `_fonte` da entrega.

## Como escolher o gancho (em `ganchos.json`)
- Leia a fala do minerado e pegue o gancho que prepara aquele assunto:
  - **erro do empresário ou da liderança:** G43 "Talvez você esteja cometendo esse erro sem perceber", G59 "Se você é empresário, precisa ouvir isso", G20 "Poucos empresários estão prestando atenção nisso";
  - **ideia que contraria o senso comum:** G36 "Isso aqui vai incomodar muita gente", G33 "Você pode até discordar, mas precisa ouvir isso", G41 "Essa é uma verdade que muita gente prefere ignorar";
  - **reflexão, fé ou vida:** G32 "Esse vídeo tem uma das melhores reflexões que eu ouvi recentemente", G46 "Esse foi o vídeo que mais me fez pensar nos últimos dias";
  - **aula ou explicação forte:** G28 "Esse cara acabou de dar uma aula sem perceber", G29 "Anota o que essa pessoa vai falar", G27 "Faz tempo que eu não vejo alguém explicar isso tão bem";
  - G34 "Cuidado!" sozinho é curto demais: só junto do G35 ("O que você vai ouvir pode mudar sua opinião").
  - **curiosidade:** G01 "Presta atenção nisso aqui", G07 "Olha o que esse cara acabou de falar" (se for mulher, não use os de "esse cara").
- Na entrega, dizer o gancho escolhido e mais 2 opções, com a família de cada um.
- Não repetir o mesmo gancho em reacts seguidos.

## Montar
1. Criar a pasta da entrega em `entregas/clientes/eduardo-schroeder/videos/<data>-react-<tema>/_CLAUDE/plano.json`. Exemplo pronto: `2026-11-28-react-melhor-funcionario`.
   - `faixas`: trechos do minerado (normalmente o vídeo todo; os respiros saem pela onda).
   - `gancho`: id do gancho.
   - `topo`: `cheio` (recorte y0), `encaixe` (faixa ya..yb inteira, com a legenda do minerado visível) ou `inteiro` (minerado em tela dividida).
2. Rodar: `uv run --directory ~/.claude/skills/editor-video python "/Volumes/HD 1TB/Agencia IA Dream/ferramentas/react-edu/montar.py" "<pasta>/_CLAUDE/plano.json"` (~1 min).
3. **Conferir:**
   - folha de quadros: a legenda do minerado não pode ficar cortada na emenda, e o rosto do Edu precisa aparecer embaixo;
   - −14 LUFS;
   - `helpers/respiros.py` sem respiros.
4. **Entregar:**
   - `node ferramentas/video-pronto.mjs` + a versão leve;
   - a legenda do post pronta, SEM @ do criador.
   - Nada é postado sem o OK do CEO.
