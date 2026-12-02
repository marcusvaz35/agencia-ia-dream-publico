---
tipo: padrao
projetos: [chronos-church]
tags: [web, deploy, atualizacao-automatica, vite, socket-io, pwa]
criado: 2026-11-28
atualizado: 2026-11-28
resumo: Telas abertas comparam os arquivos /assets carregados com os de /api/version e recarregam sozinhas, só em momento ocioso
---
# App web se atualiza sozinho após deploy

**Contexto:** o usuário quer que, havendo atualização, o app se atualize sozinho onde estiver aberto.
**O que fazer:**
- Servidor: `/api/version` sem cache, listando os nomes `/assets/...` do `dist/index.html` (mudam a cada build).
- Cliente: comparar com os `script`/`link` da própria página; checar ao reconectar o socket, ao voltar a ficar visível e a cada 60 s.
- Recarregar só ocioso: sem cronômetro rodando, sem modal ou texto sendo digitado, fora de tela cheia do navegador; trava contra laço via sessionStorage.
- Telas abertas antes disso precisam de uma recarga manual. Som automático pode ficar bloqueado até um clique.
- Não cobre a casca de apps Electron instalados.
**Exemplo:** `client/src/lib/autoUpdate.js`. Teste: trocar o nome de um asset no `index.html` e ver recarregar só depois de pausar.

Projetos: [[chronos-church]]
