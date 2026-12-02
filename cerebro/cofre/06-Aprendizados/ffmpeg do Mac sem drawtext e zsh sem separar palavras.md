---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [ffmpeg, zsh, folha-de-quadros, analise-de-referencia]
criado: 2026-11-22
resumo: O ffmpeg instalado no Mac não tem o filtro drawtext — fazer folhas de quadros com tempo via PIL; no zsh, laço com set -- $var não separa palavras — rodar com bash -c
---
# ffmpeg do Mac sem drawtext e zsh sem separar palavras

- **ffmpeg sem `drawtext`:** o build instalado no Mac dá "No such filter: 'drawtext'". Para folhas de quadros com o tempo escrito:
  - extrair os quadros com `ffmpeg -vf fps=2,scale=360:-1`;
  - montar a grade com PIL em `/Users/marcusbrito/.venvs/3d-folhas/bin/python` (o python3 do sistema não tem PIL);
  - fonte Helvetica de `/System/Library/Fonts/Helvetica.ttc`.
- **zsh não separa palavras:**
  - em `for seg in "1 5.4 1.2"; do set -- $seg; …`, o zsh não separa `$seg` e o laço sai vazio, sem erro;
  - também falha `grep … --include=*.py` (glob sem resultado);
  - solução: rodar o laço dentro de `bash -c '…'`.
- **Para medir se há trilha:**
  - `volumedetect` nas pausas da fala (−19 a −25 dB = tem trilha por baixo);
  - earshot `timeline` mostra a trilha, os efeitos e a sincronia com os cortes.

- **Analisar efeito rápido de texto:** folha de 2 quadros/s esconde trocas de 2 quadros (ex.: ciclo de fontes do "Não" na ref de culto). Para tipografia de impacto, sempre ver a palavra quadro a quadro (30 fps).

Projetos: [[Agencia IA Dream]] · Relacionado: [[Edicao de culto em igreja (referencias do CEO)]]
