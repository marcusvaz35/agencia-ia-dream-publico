---
tipo: preferencia
projetos: [Agencia IA Dream]
tags: [preferencia, frases, retencao, instagram]
criado: 2026-11-11
atualizado: 2026-11-11
resumo: Frases das 06:00 e 18:00 devem ter letra MAIOR — nos testes do CEO retém mais (a pessoa lê por mais tempo nos 5 s)
---
# Texto maior nas frases 0600 e 1800

- Regra do CEO (11/11/2026), vinda de testes dele: letra maior em vídeos de 5 s = mais tempo de leitura = mais retenção. Vale para 06:00 (cartão preto) e 18:00 (frase sobre vídeo).
- Aplicar a partir das próximas minerações/produções; as frases já agendadas até 17/11 não mudam.
- Na prática: aumentar o corpo da fonte nos dois geradores (`ferramentas/frase-sobre-video.py`), preferir frases mais curtas (até ~25 palavras) e manter dentro da zona segura.
- Pendente: ajustar o tamanho no gerador quando for produzir o próximo lote.

Relacionado: [[DNA das frases virais do Eduardo]], [[Frases 0600 e 1800]].

Projetos: [[Agencia IA Dream]]

- Implementado em 12/11/2026: `desenhar_cartao` (06h) escolhe a maior letra de 104 a 74 px que cabe em 1150 px de altura; texto longo das 18h usa `--texto-longo` (letra automática 74–36 px).
