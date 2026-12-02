---
tipo: projeto
projetos: [NOVA]
tags: [projeto]
criado: 2026-11-16
atualizado: 2026-11-16
resumo: Assistente pessoal por voz para Mac (e iPhone), com esfera de luz, memória, voz própria e Claude como cérebro.
---
# NOVA

**Pasta:** /Volumes/HD 1TB/NOVA (desenvolvimento; a cópia instalada fica em ~/NOVA e se atualiza sozinha)
**O que é:** assistente por voz que ouve, pensa, fala e age no computador; instalável em outros Macs pelo NOVA-Mac.zip (GitHub marcusvaz35/nova-instalador)
**Link fixo de download (sempre a versão mais nova):** https://github.com/marcusvaz35/nova-instalador/releases/latest/download/NOVA-Mac.zip
**Stack:** Electron + React + TypeScript; whisper.cpp (escuta); voz própria OmniVoice local; Claude (Opus 5.5) nos Macs independentes; nuvem Cloudflare só no Mac do CEO

## Padrões e decisões
- [[NOVA independente em cada Mac com chave do Claude]]
- [[Esfera da NOVA sem bracos nem pernas]]

## Histórico
- 2026-11-16: no outro Mac a fala travava e ela entendia errado → voz própria passa a falar frase por frase, Claude com esforço médio, regra de confirmar pedidos ambíguos e botão "Gerar diagnóstico" no painel (v0.9.13). Aguardando o diagnóstico do outro Mac.
- 2026-11-16: controle total no Mac instalado (pede todas as permissões do macOS de uma vez na 1ª abertura; pesquisa na web pelo Claude sem chave da OpenAI) e atualização automática agora a cada 15 min e ao acordar o Mac (v0.9.14).
- 2026-11-16: ela não parava quando mandada → 'para/chega/espera/NOVA' por cima dela (mesmo baixo) cala na hora, ignorando o eco da própria voz; também dá para parar ou corrigir enquanto ela pensa (v0.9.15).
