---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, transcricao, whisper, edicao, carro]
criado: 2026-11-18
resumo: whisper-cli -ml 1 dá palavras coladas (sem pausas) e silencedetect em dB absoluto não acha respiros com ruído de carro; use corte por onda (respiros.py) e carro-0830.py preparar
---
# Whisper-cli: palavras coladas; silêncio por dB falha no carro
- 18/11/2026 (teste do fluxo `/editar` no carro IMG_3097): `whisper-cli -ml 1 -sow` devolve cada palavra terminando onde a próxima começa; pausas não aparecem. `silencedetect` a −35 dB achou 0 silêncios por causa do ruído do carro. Para respiros: `~/.claude/skills/editor-video/helpers/respiros.py` (limiar relativo); para o carro: `ferramentas/carro-0830.py preparar`.
- Whisper alucina palavras em silêncio real ("Obrigado.", "E aí E aí"): `preparar.py` filtra por silêncio do áudio (−45 dB, ≥ 1 s).
- O mesmo bruto pode já ter sido entregue (IMG_3097 = carro de 16/11): conferir `VIDEOS-PRONTOS/` antes de refazer. Ver [[Fluxo de edicao da Agencia montado]].

Projetos: [[Agencia IA Dream]]
- 22/11/2026: ao transcrever um áudio inteiro de 64 s para conferir a fala, o whisper-cli pulou frases na virada dos blocos ("Eu montei a minha equipe…", "Quer montar…"), mas elas estavam no áudio. Antes de concluir que falta fala, transcrever de novo só a janela do trecho.
- **24/11/2026, corte por energia (vídeo dos 85%):** o corte por silêncio relativo ao piso do áudio (10º percentil + 9 dB, pausa de 0,24 s ou mais) deixou 7 respiros de 0,25 a 0,30 s.
  - Motivo: a voz era baixa (−26,7 LUFS) e, depois do ganho de +12,7 dB até −14 LUFS, o `respiros.py` mediu essas pausas abaixo de −33 dB.
  - Primeira tentativa (piso + 12 dB, pausa de 0,20 s): ainda sobraram 3 respiros, porque o piso dessa gravação era muito limpo (−68 dB).
  - O que resolveu: limiar absoluto de −44 dB no bruto, que vira −31 dB depois do ganho até −14 LUFS, o mesmo que o `respiros.py` mede. No script: `thr = max(piso + 12, -44)`, com pausa mínima de 0,20 s.
  - Depois do corte, transcrever o vídeo pronto e conferir que nenhuma palavra foi comida.

