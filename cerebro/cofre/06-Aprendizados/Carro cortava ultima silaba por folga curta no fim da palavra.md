---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [carro, whisper, corte, edicao]
criado: 2026-11-18
resumo: O Whisper marca o fim das palavras cedo; folga de 0,08 s no corte cortava a última sílaba — usar ~0,22 s limitada à próxima palavra
---
# Carro cortava a última sílaba
- 18/11/2026: CEO viu palavras finais cortadas nos carros do Marcus. `PAD_FIM` do `ferramentas/carro-0830.py` era 0,08 s; subiu para 0,22 s, limitado a `próxima palavra.ini + 0,06` quando ela é cortada (não pega a muleta). Backup `carro-0830.py.bak-antes-pad-18-11`.
- Ao marcar `cortar_extra`, preservar "Ah, mas…", "E eu…" que abrem uma fala: cortar demais deixa frase quebrada.
- Render rápido: usar proxy 1080p 30 fps como `fonte` do plano (4K 60 fps no select levava ~7 min).
- Conferir pós-render re-transcrevendo o final e comparando com o texto esperado.

Projetos: [[Agencia IA Dream]]

- Conferir pos-render com `whisper-cli -mc 0` (sem contexto): com contexto o Whisper repete frases e parece erro de edicao (18/11/2026).
