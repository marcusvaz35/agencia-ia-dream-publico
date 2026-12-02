---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, frases, bia, influenciadora-virtual, reels, tipografia]
criado: 2026-11-30
atualizado: 2026-11-30
resumo: Frase motivadora de manhã no perfil da Bia - um plano só de paisagem, texto branco em Apple Garamond apertada e inflada em bolha, sem fala; gerador em ferramentas/frase-manha-bia
---
# Frase da manhã da Bia sobre paisagem
- **Pedido (CEO, 30/11/2026):** frases motivadoras todo dia de manhã no perfil da Bia, com vídeo de paisagem bonita e frase que impacta, sempre pelo método PAE. Referência: @r07qxo Download 25.
- **Visual medido:** 11,7 s, um plano só, texto fixo, sem fala. Letra quase idêntica à Apple Garamond Regular com letras apertadas (−0,024 em), espaço a 78%, entrelinha 0,93 e curva de bolha (centro maior).
- **Ferramenta:** `ferramentas/frase-manha-bia/gerar.py` (texto em linhas separadas por |, fundo em vídeo ou imagem, saída sem áudio).
- **Frases:** originais, na estrutura das que venceram, porque texto de outro perfil não se copia; igual só se o CEO mandar o print. Versículo e ditado sem dono podem entrar iguais.
## Mineração das 10 primeiras (30/11/2026)
- 10 referências, 10 criadores, 3,9 a 17 mi de views; 10 frases aprovadas no PAE em `entregas/projetos/2026-11-26-influenciadora-ia-cafe/frases-manha/2026-11-30-mineracao-10-frases.md`.
- **Frase que venceu volta com outra paisagem:** a referência do CEO é repeteco de uma frase de agosto (17 mi) e fez 1,5 mi em cerca de 20 h.
- **Bênção do dia é o que mais se envia** (envios de 37% a 67% das curtidas); reflexão ganha curtida e repost. Alternar as duas na ordem das manhãs.
- **Alcance não vira seguidor sozinho** (9,7 mi de views em perfil com 2,5 mil seguidores): assinatura, nome de série e legenda com a voz dela em todo vídeo.
- Três das campeãs não passariam no PAE (algo novo 1): vencem por público grande; copiar igual levaria a parte fraca para conta nova.
- Paisagem: Pexels licença Free (uso comercial; não dizer que a Bia filmou). Tamanho sem baixar: `curl -sIL https://www.pexels.com/download/video/<id>/`.

## Montagem em lote (30/11/2026)
- `ferramentas/frase-manha-bia/montar_lote.py <lote.json> <saida>` (opção `--so 02,05`): recebe lista com fundo, linhas, trecho, velocidade, curva de luz, saturação e véu; gera o vídeo e um PNG do texto (para pôr o @ depois).
- **Ver um quadro de cada antes de renderizar** e calibrar: escurecer demais mata a paisagem. O que deu certo: curva suave por vídeo (teto de 66% a 88%), vinheta fraca (PI/9) e um véu difuso só atrás do texto.
- **Quebra de linha:** na bolha, as linhas de cima e de baixo encolhem; as mais longas ficam no meio e a quebra respeita o sentido.
- **Olhar o vídeo inteiro:** a capa não mostra tudo (um deles tinha um túnel laranja no meio). Procurar corte e mudança de luz com `select='gt(scene,0.12)'`.
- **Câmera lenta em cena rápida** (estrada em hiperlapso): a interpolação por movimento quadricula árvores e deixa carro fantasma; usar fusão de quadros (`"fusao": true` no lote) e terminar antes de placa, rotatória e carro na contramão.
- **Vídeo HDR (HLG):** o ffmpeg daqui não tem zscale; converter com `avconvert -p Preset1920x1080` (sai bt709).

- **Assinatura:** @acheiabia (confirmado pelo CEO em 30/11/2026), pequeno, logo abaixo da frase, mesma letra. `montar_lote.py … --assina @acheiabia`.
- **Música (CEO, 30/11/2026):** a mesma do vídeo minerado de cada frase, pelo áudio oficial no celular (não embutir no arquivo). Lista em `frases-manha/prontos-assinados/musicas-das-referencias.md`. A mineração deve anotar o link do áudio de cada referência. A leitura da mensagem ("nao pegue as mesmas musicas…") ainda precisa de confirmação do CEO.
- Ver [[Metodo PAE de viralizacao]], [[Bia e influenciadora de lifestyle e nao perfil de cafe]] e [[Frase minerada igual e com os 3 pontos]].

Projetos: [[Agencia IA Dream]]
