---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, magnific, navegador]
criado: 2026-11-30
atualizado: 2026-11-30
resumo: No Magnific, digitar ou apagar com a página de uma criação aberta aciona atalhos (Backspace apaga a criação); conferir se o campo está focado antes de digitar
---
# Teclado solto no Magnific pode apagar criação

- **O que houve (30/11/2026):** um clique no botão de cancelar abriu a página da criação, e o cmd+A seguido de Backspace mostrou "Creation deleted". Na conferência não faltou nenhum item nosso e a lixeira estava vazia.
- **Regra:** antes de digitar, confirmar por script que o elemento ativo é o campo do pedido (`document.activeElement.isContentEditable`). Nunca mandar cmd+A e Backspace às cegas.
- **Cartão que cobre o campo:** depois de trocar o primeiro quadro, o cartão de prévia fica por cima do campo; afastar o mouse e só então clicar.
- **Cliques por coordenada:** a janela muda de tamanho e o aviso "servers busy" empurra o painel; preferir clicar pelo texto do botão.

Ligado a [[Trocar a personagem de um video real pela Bia com IA]] e [[Magnific por conector oficial]]. Projetos: [[Agencia IA Dream]]
- **Limite da conferência:** as contagens batem (3 clipes e 10 imagens do lote), mas não dá para saber o que o aviso apagou; a conta é compartilhada. Contado ao CEO.
- **01/12/2026:** o histórico do Magnific aberto pelo Chrome não mostra mais nenhuma criação de 30/11 (passa de 01/12 direto para 26/11). Não se sabe quem ou o que removeu; o aviso de 30/11 era de um item só. Regra: baixar clipes e imagens base no mesmo dia e não usar o Magnific como arquivo.
