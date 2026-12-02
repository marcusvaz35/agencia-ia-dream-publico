---
tipo: aprendizado
projetos: [chronos-church]
tags: [vite, build, deploy, componente-compartilhado, verificacao]
criado: 2026-11-28
atualizado: 2026-11-28
resumo: Editar o código não muda o site servido de dist/ (precisa build e servidor no ar) e mudar componente compartilhado exige conferir todas as telas
---
# Produção serve o build compilado, não o código editado

- Erro: foi dito ao usuário que o link servido pelo Mac já refletia a mudança "na hora". O servidor entrega `client/dist`, então só muda após `npm run build` e com o servidor rodando. Antes de afirmar, conferir o link e a versão servida.
- Erro: uma caixa estilizada para o telão, posta no componente de cronômetro, apareceu também nos cartões do operador. Antes de alterar componente compartilhado, procurar todos os usos e condicionar pela variante.

Projetos: [[chronos-church]]
