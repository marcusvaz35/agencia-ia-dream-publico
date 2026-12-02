---
tipo: aprendizado
projetos: [Avatar]
tags: [supabase, plano-gratis, limites]
criado: 2026-11-17
atualizado: 2026-11-17
resumo: O plano grátis do Supabase só permite 2 projetos ativos somando todas as organizações; para um projeto novo é preciso pausar/apagar outro, pagar ou reaproveitar um projeto vazio
---
# Supabase grátis limita 2 projetos ativos

- Visto em 17/11/2026 no [[Avatar]]: "Unable to create project under Free Plan organization" — limite de **2 projetos grátis ativos por pessoa, somando todas as organizações** (o CEO tinha viral-intelligence em chronos-church + "marcusvaz35's Project" em Marcus).
- Solução usada: conferir que "marcusvaz35's Project" estava vazio (0 tabelas, 0 usuários, 0 arquivos) e reaproveitá-lo para o Clone Studio, sem pausar o viral-intelligence.
- Dicas: o SQL Editor avisa "operação destrutiva" e "sem RLS" mesmo quando o script liga RLS depois em bloco `do $$` — escolher "Run and enable RLS". Colar SQL grande: `pbcopy` + Cmd+V no editor. O editor bloqueia sair da página com edição não salva — abrir outra aba.
- O login no Supabase do CEO funciona no Chrome do Mac (já logado); no navegador do app não está logado.
