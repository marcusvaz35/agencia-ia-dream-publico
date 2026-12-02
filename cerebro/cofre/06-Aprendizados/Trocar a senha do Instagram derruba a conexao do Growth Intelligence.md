---
tipo: aprendizado
projetos: [contador e metrica]
tags: [aprendizado, instagram, oauth, token]
criado: 2026-11-23
atualizado: 2026-11-23
resumo: Trocar a senha do Instagram invalida o token (erro 190) e a conta para de coletar até reconectar; o histórico de seguidores do intervalo não volta
---
# Trocar a senha do Instagram derruba a conexao do Growth Intelligence
- 18/11/2026: a senha de @schroedereduardo foi trocada; a Meta invalidou o token (erro 190) e a conta ficou como `token_expired` até 23/11.
- Correção: com o Chrome já logado na conta, abrir `/auth/instagram/start` (sem `add=1`, que força novo login), conferir o @ na tela de consentimento e Permitir. Seguidores, insights e mídias voltam em cerca de 1 min.
- Limite: os snapshots de seguidores do período parado não podem ser recuperados pela API.

Projetos: [[contador e metrica]]
