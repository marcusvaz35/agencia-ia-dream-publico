# Molde "estilo r07qxo" (acabamento de corte de palestra)

Faz o acabamento de um corte limpo de palestra no estilo medido em
`conhecimento/referencias-video/palestras/r07qxo-download8-estilo.md`: cor de cinema escura, texto branco palavra
por palavra perto da pessoa (pequeno, médio e GRANDE nos destaques), riscos de luz nas viradas, pisca preto numa
pergunta, plateia em preto e branco quando a fonte tem, 1 destaque atrás da pessoa, fecho dessaturado e saída
escorrendo para o preto. **Sem trilha e sem efeito sonoro** (palestra): o áudio do corte é copiado sem mexer.

Responsável: `editor-de-video`. Quem entrega o corte limpo: `editor-de-palestras`.

## Comando

```bash
uv run --directory ~/.claude/skills/editor-video python \
  "/Volumes/HD 1TB/Agencia IA Dream/ferramentas/estilo-r07qxo/aplicar.py" \
  --corte "<corte limpo 1080x1920>.mp4" \
  --palavras "<palavras.json>" \
  --ganchos "<ganchos.md>" \
  --saida "<pasta de entrega>/<nome>.mp4"
```

Depois, sempre:

```bash
uv run --directory ~/.claude/skills/editor-video python helpers/portao.py "<nome>.mp4"
```

Só entrega com "PASSOU". Tempo: ~3 min para 13 s (o recorte da pessoa leva ~25 s por segundo do destaque);
para 60 a 90 s conte uns 8 a 12 min. Os temporários vão para `/Volumes/HD 1TB/Agencia IA Dream/agencia-estilo-r07qxo/trabalho/<nome>/`
(disco interno): `plano.json` (todos os grupos, tamanhos, posições e tempos), `hf/` (projeto HyperFrames da camada
de texto, abre no estúdio), `base.mov`, `camada/`.

## Entradas

- `--corte`: 1080x1920, 30 qps, só voz a -14 LUFS (respiros já tirados). Sem legenda nem headline.
- `--palavras`: tempo de cada palavra NA LINHA DO TEMPO DO CORTE, na ordem falada. Aceita
  `{"palavras":[{"palavra","inicio","fim"}]}`, uma lista simples, o `palavras_onda.json` da skill editor-video ou
  uma transcrição da skill (acha sozinho `word/text`, `start/inicio`, `end/fim`). Use o tempo medido na onda
  (`helpers/palavras_na_onda.py`): o Whisper adianta até 0,3 s.
- `--ganchos`: o `ganchos.md`; lê os itens de lista debaixo de um título com "destaque" (ex.: `## Palavras de
  destaque`) ou uma linha `Destaques: a, b, c`. Também dá para passar direto: `--destaques "real, invisível"`.
  Cada destaque fica GRANDE só na 1ª vez que é dito (`--destaque-todas` para todas). Frase de destaque: só as
  palavras de conteúdo ficam GRANDES.

## Opções

| Opção | Padrão | O que faz |
|---|---|---|
| `--claro` | desligado | tom claro (pedido do CEO para a Jéssika): pretos em ~16–20/255, exposição para cima (pele alvo 0,60), vinheta leve. Rosto e torso ficam mais claros que a fonte; texto, telas escuras, preto e branco e risco de luz continuam |
| `--tom padrao\|sobrio` | padrao | `sobrio` para tema delicado (luto, doença): as palavras acendem devagar do desfoque (sem pulo), GRANDE em 0,6 s, saem apagando, sem risco de luz, sem pisca, sem digitação; tela cheia entra e sai em fusão. Use junto `--aproximar 1.15` |
| `--tela "17.2-20.4"` | nenhum | destaque em tela cheia sobre fundo escuro com a frase DITA nesse trecho (uma palavra por vez, a GRANDE na linha dela). Para cobrir trecho em que a pessoa sai do quadro |
| `--aproximar 1.25` | 1,25 | aproximação no gancho (frases até 3,2 s) e nas frases de destaque; enquadramento parado por frase, sem zoom contínuo; nunca corta rosto nem a mão com o microfone (se não couber, desce para 1,12 ou 1,0) |
| `--medio 1.12` | 1,12 | plano médio que alterna com o aberto nas frases comuns |
| `--pb auto\|off` | auto | palestrante em preto e branco (quente/frio, como a plateia da referência) em 1 frase de destaque a cada ~25 s. É a troca honesta pela plateia que a transmissão não tem |
| `--logo auto\|off` | auto | acha o logo da transmissão no canto de cima (moldes em `modelo/logo_transmissao_cn*.png`, só para detectar); tenta tirar pelo enquadramento e, se não der sem cortar rosto/mãos, escurece só aquele canto (janela de cor) |
| `--plateia "12.3-14.1,30-31.5"` | nenhum | trechos DO CORTE que já mostram plateia: preto e branco quente/frio e texto sem regra de rosto |
| `--insercoes ins.json` | nenhum | planos de plateia tirados da fonte, por cima do corte (a voz continua): `[{"em": 5.2, "dur": 1.4, "arquivo": "<fonte>", "inicio": 1234.5, "modo": "faixas"}]`. `faixas` = plano horizontal empilhado 3 vezes (como a referência); `recorte` = 9:16 do plano, com `"x": 0.0 a 1.0` |
| `--cartao "8.2-10.4"` | nenhum | cartão de anéis vermelho/creme com a frase DITA nesse trecho (máx. 1 por vídeo; o texto é a própria fala, não dá para inventar) |
| `--atras auto\|off\|<palavra>` | auto | 1 palavra GRANDE atrás da pessoa; o molde recorta a pessoa (local, grátis) e acha a altura em que ela tapa só ~25% da palavra |
| `--pisca auto\|off\|<s>` | auto | pisca preto quadro sim, quadro não (0,5 s) na 1ª pergunta; com um número (s no corte) pisca nesse tempo, para escolher a pergunta forte |
| `--fim-pb auto\|off\|<s>` | auto | última frase dessaturada com fusão de 6 quadros (como a referência) |
| `--segura-fim 0.45` | 0,45 s | quadro parado depois da última palavra para o texto escorrer e a limpada para o preto (o áudio não muda; o vídeo fica até 0,45 s mais longo que o som) |
| `--max-palavras 3` | 3 | palavras por grupo na tela (regra da Agência; a referência chega a 7) |
| `--grande "câncer,você"` | nenhum | escolhe a palavra que fica GRANDE dentro da frase de destaque (senão: número, depois a palavra de conteúdo mais longa; nunca a mesma GRANDE duas vezes em 15 s) |
| `--ocultar "Patrícia"` | nenhum | palavra que não vai para a tela (ex.: nome de pessoa) |
| `--nomes "Wall Street"` | nenhum | mantém maiúscula (nome próprio). Deus e Jesus já saem com maiúscula; o resto sai minúsculo, como na referência |
| `--corrigir "pitir=piti"` | nenhum | conserta palavra errada da transcrição |
| `--mover "g075:-80,0"` | nenhum | desloca um grupo de texto (id do `plano.json`) depois do posicionamento automático, preso à zona segura; para quando o leitor do portão junta a palavra com algo claro do fundo e mede a caixa fora da zona. Vários: separe com `;` |
| `--de 0 --ate 15` | vídeo todo | aplica só num trecho (amostra) |

## O que o molde decide sozinho

- Grupos de até 3 palavras quebrados em lugar natural (nunca terminando em "o", "de", "que"…).
- Tamanhos: pequeno 64 px, médio 96 px, GRANDE 150 px (cabe em 780 px), fonte Archivo 700 largura 108%
  (`modelo/assets/fonts`, licença OFL), branco `#F6FAFB`, minúsculas, só o "?" fica.
- Arranjo: linha, escada ou linha aberta; pilha quando tem GRANDE.
- Posição: perto da pessoa, dentro da zona segura com folga (x 158–922, y 246–1514), nunca no rosto
  (YuNet), procurando a parte mais escura da imagem. Em fundo claro (roupa branca) põe uma sombra suave.
- Entradas: sobe com máscara (padrão), acende do cinza, digita com "_" (1 em 4 grupos com palavra longa),
  desfocada; GRANDE sobe com desfoque. Saídas: corte seco, borrão para a direita ou apaga subindo.
- Riscos de luz: abertura, cartão, tela cheia, inserções e juntas grandes (1 a cada ~10 s).
- Destaques do `ganchos.md`: numa frase de destaque UMA palavra fica GRANDE (a palavra de conteúdo mais longa) e
  as outras palavras de conteúdo ficam no médio; o tempo escrito no ganchos.md escolhe a ocorrência certa.
- Texto atrás da pessoa: só a palavra GRANDE vai para trás (o miolo some atrás da cabeça/pescoço, as pontas
  ficam); as palavras pequenas do grupo ficam na frente, fora do rosto.

## Cor e luz (automático)

- Antes da cor do estilo, o molde mede a parte iluminada do rosto (90º percentil da pele, que não depende do tom
  de pele) e levanta a exposição se a fonte estiver escura (alvo 0,52). Trechos em que a transmissão fica quase
  preta ganham luz própria, para não virar quadro preto.
- Curva: pretos em ~6/255 com sombra roxo-azulada, pele preservada, luz creme; vinheta e grão leve (2).
- Logo da transmissão: mancha escura suave que segue o logo quadro a quadro (4 por segundo) e nunca encosta no rosto.
- Texto: nunca número atrás da pessoa; maiúscula só em Deus, Jesus, siglas e `--nomes` (pronomes como "Ele" saem
  minúsculos).

## Pedido para quem faz o corte limpo (editor-de-palestras)

1. 1080x1920, 30 qps, voz a -14 LUFS, respiros tirados; se der, 0,3 a 0,5 s de sala depois da última palavra.
2. A transmissão da CN tem os canais com fase invertida: usar só um canal (somar os dois apaga a voz).
3. O recorte vertical não pode pegar o logo da transmissão (canto de cima à direita da fonte).
4. Mandar `palavras.json` no tempo do corte e o `ganchos.md` com a seção de destaques.
5. Listar os trechos de plateia que existirem na fonte (tempo na fonte) e os que já estão no corte.

## Limites

- Conserto de 02/12/2026: no arranjo "espalhado", palavras largas deixavam o espaço entre elas negativo e uma tapava a outra ("tem regras sobre", "eu tô enxergando"); agora o espaço nunca fica abaixo do normal e o bloco largo demais é reduzido inteiro (o portão não pega palavra encavalada: conferir com os olhos).

- A camada de texto é um projeto HyperFrames gerado (abre no estúdio em `trabalho/<nome>/hf`); o lint passa sem
  erro, com avisos de organização (os grupos ficam na composição principal).
- Texto atrás da pessoa é composição 2,5D com recorte por IA local (`hyperframes remove-background`): cabelo e
  mão rápida podem ter borda.
- Cor medida da referência aplicada por ffmpeg (curvas, equilíbrio de cor, vinheta e grão); câmera de cinema,
  desfoque de fundo e ângulos não se criam a partir de transmissão.
