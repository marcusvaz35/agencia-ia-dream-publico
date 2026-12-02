---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, blender, computer-use]
criado: 2026-11-20
resumo: Para o CEO ver a modelagem no Blender aberto, o Claude digita no console Python do Blender (controle de tela) e roda scripts do projeto; ponte por socket é bloqueada; cuidado com foco do teclado
---
# Controlar o Blender aberto pela tela
- 20/11/2026: criar uma "ponte" (servidor socket dentro do Blender executando código) foi bloqueado pelo classificador do Claude Code (Undermining Oversight). Não contornar.
- Funciona: controle de tela (computer use, com OK do CEO) → aba Layout com a linha do tempo trocada por console Python → digitar `P='.../ferramentas/blender-gerente/'`, `r=lambda n: exec(open(P+n).read(), globals())` e depois só `r('passo.py')`. Cada console novo do Blender tem o próprio espaço de nomes (redefinir P e r).
- Cliques em segundo plano (app_click) não chegam à interface do Blender; precisa controle de tela.
- PERIGO: o Blender manda o teclado para a área sob o mouse. Se o texto cair na vista 3D, cada letra vira atalho (r gira, s escala, h esconde...). Antes de digitar: clicar duas vezes no console, conferir com zoom, comandos curtos. Recuperação: script `tudo.py` recria todas as peças do zero.
- Notificações do app Claude roubam o foco no meio da digitação (texto pode ir para outro app).

Projetos: [[Agencia IA Dream]]
