---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, design, overlay, video]
criado: 2026-11-16
atualizado: 2026-11-16
resumo: Como deixar mais atrativo um overlay PNG transparente com valor (lower third) — valor em ouro, rótulo pequeno espaçado, contorno degradê e halo, sem mudar a informação
---
# Arte de lower third com valor (overlay transparente)

- Caso (16/11/2026): "INVESTIMENTO R$ 80 MIL" da cafeteria do cliente, PNG RGBA 1080x1920 com a pílula no terço de baixo e a foto da máquina saindo do topo.
- Receita que o CEO aprovou para "deixar mais atrativo" (script em `entregas/.../artes/2026-11-16-investimento-80mil/fonte/arte.py`): apagar o texto antigo por inpaint (OpenCV) e suavizar o fade da foto para preto; valor em Averta Black com degradê dourado + sombra, centralizado na área escura; rótulo "INVESTIMENTO" pequeno, branco, letras espaçadas, com filete dourado; contorno vermelho→ouro só na pílula; halo laranja (alfa) em toda a silhueta; sem faixa de brilho por cima da foto (ficou artefato).
- Regras: mesma informação (nenhum claim novo, como "a partir de"); manter 1080x1920 transparente; texto e valor dentro de x 140–940; conferir sobre fundo claro E escuro e sobre um quadro do vídeo real; uso do `uv run --directory ~/.claude/skills/editor-video python` salva relativo à pasta da skill — usar caminho absoluto no `save`.
- Versão animada (pop + brilho, ProRes 4444 com alfa) foi oferecida, não pedida.

Projetos: [[Agencia IA Dream]]
