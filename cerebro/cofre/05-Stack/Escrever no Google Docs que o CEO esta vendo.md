---
tipo: stack
projetos: [Agencia IA Dream]
tags: [google-docs, chrome, computer-use, conector, stack]
criado: 2026-11-30
atualizado: 2026-11-30
resumo: Quando o CEO diz "coloque no doc aberto no Chrome" - pedir leitura da tela do Chrome, tirar o código do endereço com zoom (l/I e 0/O confundem), abrir pelo conector do Google Docs testando as variações, escrever e conferir
---
# Escrever no Google Docs que o CEO está vendo

- A aba do CEO não aparece para o Claude in Chrome (só o grupo de abas dele), e documento recém-criado não sai na busca do Drive.
- **Caminho que funcionou (30/11/2026):** pedir acesso de LEITURA ao Google Chrome pelo computer-use (a 1ª chamada avisa, repetir no mesmo turno) → `app_screenshot` → `app_zoom` na barra de endereço → o código tem 44 caracteres e a letra confunde `l` com `I`: testar as variações com `read_doc` (a errada só devolve "não encontrado").
- **Escrever:** texto e títulos em um lote; tabelas com `docs_index.py new-table` (skill google-workspace), de baixo para cima; depois links, largura das colunas, cabeçalho fixo e letra 10. Cada lote com a revisão lida na hora. Conferir a tabela lida de volta contra o planejado.
- Documento com tabela grande devolve leitura de ~250 mil caracteres: usar o arquivo salvo, não a conversa.
- Ver [[Agencia IA Dream]].
- **Documento vivo (30/11/2026):** para ir acrescentando linhas: agente grava no CSV → vigia em segundo plano avisa o gerente → `doc_add.py` calcula a linha certa na tabela (de baixo para cima, pela posição da linha seguinte) → escreve com a revisão lida na hora → confere lendo de volta → marca como já colocado.
