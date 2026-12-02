# Registro · reel "barriga chapada" (01/12/2026)
- Fonte: gravação de tela do CEO (`~/Movies/2026-12-01 11-58-18.mp4`, 1080x1920, 60 fps). Recorte do reel `crop=948:1574:17:346`, 30 fps; laço completo nos quadros 358–783. Cortes: A 358, B 481, C 548, D 629, E 692. Faixa de baixo cortada na gravação, completada com chão.
- Movimentos: `_CLAUDE/mov-*.mp4` (A 4,0 s, os outros 3,0 s em vai e volta; texto apagado, fundo desfocado). Script `preparar.py`.
- Imagens (Nano Banana 2.1, 1K, grátis): D 6223701470, A 6223752633, B 6223779018, C 6223784925, E 6223793038. NÃO baixadas (só no Magnific).
- Teste: plano D, Kling 3.0 Motion Control, 1080p, Scene: Image, 450 (lido no botão; saldo 15,9 → 15,4 mil). Criação Cq0JhXDEEy, `midia/BC-D-Cq0JhXDEEy.mp4` (1072x1936, 2,67 s), imagem 6223800850. Cerca de 9 min.
- Falta: A 600 (conta) + B, C, E 450 cada = 1.950.

## Versão final com a roupa original (01/12/2026, 14:30)
- CEO: "a roupas deixe as mesmas do video original". Imagens refeitas (grátis): D 6225252619, B 6225269793, C 6225274971, E 6225277962, A 6225296942 (a primeira A, 6225284884, inventou um celular no canto). As de camiseta e as edições de expressão (6225042373, 6225037582) não foram usadas.
- Clipes Kling 3.0 MC 1080p: A BCv2-s7vcKNfl8e (600), B gOfTrIVSXO, C rgIzbCYxtc, D N2kIP3c6D9, E P3bBOcw42C (450 cada) = 2.400, preço lido no botão de todos. Saldo 14,8 → 12,3 mil (outra pessoa gerando no mesmo horário). Teste anterior com camiseta: 450. Total da cena: 2.850.
- Montagem: `montar.py`, texto em y 1455–1513 (na altura do original cobria o rosto ou sumia na coluna clara). 13,4 s.
- Cara de choro: funcionou pedindo a expressão na imagem base e no pedido do clipe.

## v2: rosto corrigido (01/12/2026)
- CEO: "o rosto não ficou igual da Bia". Causa: no plano aberto o rosto tem ~100 px e saiu sem óculos, sem sardas e com outro formato; eu entreguei sem comparar com a ficha.
- Correção: passe de cabeça. `cabeca.py` rastreia e amplia uma janela 9:16 na cabeça; rosto borrado + ficha no Nano Banana (grátis): A 6225973911, B 6225968624, C 6225786717, D 6225962264, E 6225933945; Kling 2.6 Motion Control 720p, Scene: Video, 150 cada = 750 (preço lido no botão em todos). Clipes `midia/CAB-{A..E}.mp4`. `colar.py` alinha pelos pontos do rosto e cola só a diferença em YUV, sem cobrir perna/pé; no A, limitado à silhueta (fundo estático).
- Conferido: rosto contra a ficha nos 5 planos; cor igual (YUV); tremor igual ao de antes. Saldo 12,3 → 11,1 mil (750 nossos; o resto é uso de outra pessoa). v1 guardada em `_CLAUDE/35_v1-rosto-errado.mp4`.
- A conexão com o Chrome caiu 2 vezes durante cliques pagos: conferi o contador e a fila antes de seguir; nada foi cobrado em dobro.
