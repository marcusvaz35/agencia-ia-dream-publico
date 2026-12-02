---
tipo: projeto
projetos: [chronos-church]
tags: [projeto, igreja, telao, cronometro, tempo-real]
criado: 2026-11-28
atualizado: 2026-11-29
resumo: Cronômetro de culto com painel do operador e telão em tempo real (web + apps desktop), publicado no Render com dados no Supabase
---
# chronos-church

**Pasta:** /Volumes/HD 1TB/chronos-church
**O que é:** controle de tempo de culto: o operador comanda os momentos e avisos, o telão mostra em tempo real.
**Stack:** React + Vite + Tailwind, Node + Express + Socket.IO, Electron (operador e receptor do telão), Supabase, Docker (Node 22) no Render.
**Links:** https://chronos-church.onrender.com (telão em /display). Push na main publica sozinho.

## Padrões e decisões
- [[App web se atualiza sozinho apos deploy]]
- [[Avisos no telao legiveis do palco]]
- [[Producao serve o build compilado, nao o codigo editado]]
- [[Site moderno abrir em iPad antigo]]
- [[Armadilhas da build legada do Vite para iOS 9]]

## Histórico
- 28/11/2026: aviso do telão ampliado, relógio reduzido e atualização automática das telas web publicada.
- 28/11/2026: aviso "Encerrando" virou alerta vermelho pulsante no telão (publicado).
- 29/11/2026: suporte a aparelhos antigos (iOS 9) publicado; aguarda teste no iPad real.
