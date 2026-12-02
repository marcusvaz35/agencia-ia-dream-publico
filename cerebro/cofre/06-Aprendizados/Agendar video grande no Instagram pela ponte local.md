---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, instagram, agendamento, upload]
criado: 2026-11-17
resumo: Passo a passo que funcionou em 17/11 para agendar Reels de 30–80 MB no Instagram web pela ponte local (file_upload do Chrome só aceita ~10 MB)
---
# Agendar vídeo grande pela ponte local
- `file_upload` da extensão só aceita ~10 MB; para arquivo cheio: `python3 -m http.server 8799 --bind 127.0.0.1` numa pasta com os mp4 + `ponte.html` (fetch do arquivo e `window.opener.postMessage(buf,'https://www.instagram.com')`). Na página scheduled_content: injetar listener de `message` (origin `http://127.0.0.1:8799`) que monta `File`+`DataTransfer` no `input[type=file]` e um botão fixo que faz `window.open(ponte.html?f=...)`; clicar o botão de verdade (precisa de gesto). Ao fim: desligar o servidor e apagar a pasta.
- Fluxo: Programar conteúdo → ponte → ícone de corte → Original → Avançar ×2 → legenda → data → hora (clicar nas horas, digitar `09`; clicar nos minutos, digitar `00`) → Programar; upload de 30–80 MB leva ~40–60 s. Conferir legenda por `innerText` do textbox e o resultado em scheduled_content.
- Antes: conferir que a conta logada é a do cliente (ver [[Chrome do Mac logado na conta errada do Instagram]]). Relacionado: [[Nao subir a versao leve no Instagram]].

- Coordenadas mudam: a janela do Chrome varia (1534x784 ou 1568x750); depois de abrir o modal, tirar screenshot e conferir onde estão corte, Avançar, data e hora antes de clicar. Arquivo de 125 MB (82 s) subiu normalmente (~1–2 min). Reels sobem em 5 vídeos por rodada sem problema; 22–26/11 ficou com 9:00 e 12:00 (10 posts).

Projetos: [[Agencia IA Dream]]
