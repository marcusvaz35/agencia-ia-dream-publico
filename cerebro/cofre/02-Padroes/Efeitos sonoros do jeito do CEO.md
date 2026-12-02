---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [edicao, efeitos-sonoros, sfx, nivel, padrao-do-ceo]
criado: 2026-11-24
atualizado: 2026-11-24
resumo: Pelo exemplo do próprio CEO, o efeito sonoro entra em cada elemento que aparece na tela, é audível (5 a 12 dB acima da voz no momento) e usa bipe e chiado como acento
---
# Efeitos sonoros do jeito do CEO

- Em 24/11/2026 o CEO pegou a nossa v02 de "Pare de defender o seu preço" e pôs efeitos ele mesmo: "para que você entenda o que fazer, fica mais profissional assim". Arquivo: `~/Desktop/video edu avatqr 2.mp4`.
- **Como foi analisado:** a nossa v02 foi alinhada com a dele e subtraída pelo espectro, sobrando só o que ele acrescentou. Cada som foi conferido com o Earshot e comparado com o quadro da tela.
- **O que ele fez:**
  - **Um som em cada elemento que entra:** cada balão de conversa ("Nossa, está muito caro", a proposta, "Eu pago 40", "40.", a pergunta, as frases do encerramento), o cartão "acabou de acontecer" e a palavra "VALORIZADO".
    - Foram 10 sons novos em 103 s, e ele manteve os 9 nossos.
    - Tipo: swish ou whoosh curto, de ~0,3 s e sem grave.
  - **Volume alto:** no momento do efeito, o som fica de 5 a 12 dB acima do nível médio da voz em volta (mediana de ~+8 dB). Os nossos ficavam de 16 a 18 dB abaixo da voz e quase não apareciam.
  - **Acentos:** `beep-nextel` na palavra grande "VALORIZADO" e `riser-1` (chiado curto) na abertura da cena "ao longo dos anos".
- **Como aplicar:**
  - som em todo balão, cartão ou palavra grande que entra;
  - efeito audível, e não escondido;
  - bipe só no destaque principal (1 ou 2 por vídeo);
  - sons só da pasta dele.
- **Onde a regra foi aplicada:** `conhecimento/efeitos-sonoros.md`, `ferramentas/sfx-ceo/` (o `beep-nextel` e o `riser-1` viraram "maduros"), os agentes de edição e o molde (`som.py` com os níveis subidos e os tipos `destaque` e `abertura`).
- **Isto corrige** a leitura antiga de [[Efeitos sonoros maduros sem som infantil]]: o que o CEO não quer é excesso de estalo infantil. Som presente e alto, em cada entrada, é o que ele quer.
- Ver [[Efeitos sonoros sempre da pasta do CEO]] e [[Agencia IA Dream]].
