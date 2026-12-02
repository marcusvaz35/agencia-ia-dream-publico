---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, edicao, palestra, r07qxo, conferencia]
criado: 2026-12-02
atualizado: 2026-12-02
resumo: No arranjo "espalhado" do molde estilo-r07qxo, palavras largas davam espaço negativo e se encavalavam; o portão não pega, só o olho em quadro do meio do grupo
---
# Molde r07qxo encavalava palavras largas

- **O que houve (02/12/2026, cortes do Filipão):** "tem regras sobre" e "eu tô enxergando" saíram com uma palavra por cima da outra por quase 1 s. O portão deu PASSOU mesmo assim.
- **Causa:** no arranjo "espalhado", o espaço era (alvo 660 px − soma das larguras) ÷ vãos. Com palavras médias largas, a soma passava de 660 px e o espaço ficava negativo (−21 e −28 px).
- **Conserto:** em `ferramentas/estilo-r07qxo/aplicar.py`, o espaço nunca fica abaixo do normal (0,26 do corpo). Se o bloco passar de 750 px, o molde reduz o bloco inteiro.
- **Como conferir (vale para qualquer camada de texto):**
  - olhar um quadro do MEIO de cada grupo com tamanhos misturados ou espalhados, lido do `plano.json`;
  - não usar o quadro do fim do grupo, porque a saída em borrão para a direita parece encavalada e não é;
  - dá para achar todos os grupos de risco somando as larguras com a mesma fonte (Archivo 700/108).
- **Envio ao CEO:** vídeo acima de 30 MB não chega pelo envio de arquivo no celular; mandar a versão `-leve` só para ver, lembrando que para postar vale o original.

Ligado a [[Corte de palestra no estilo r07qxo com palavras em destaque]] e [[Agencia IA Dream]].
