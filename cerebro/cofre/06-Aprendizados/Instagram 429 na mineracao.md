---
tipo: aprendizado
projeto: Agencia IA Dream
data: 2026-11-14
---
# Instagram 429 na mineração
- Em buscas longas no Instagram pelo navegador (muitas páginas de post seguidas), o Instagram passa a devolver erro 429 (excesso de pedidos).
- Saída usada: ler as métricas direto na tela do Reel e fazer a triagem de curtidas com yt-dlp; números finais sempre conferidos na página.
- A ferramenta de permissões bloqueia chamar a API interna de busca do Instagram — não contornar.

Projetos: [[Agencia IA Dream]]

- 21/11/2026: o yt-dlp com `-f "bv*+ba/b"` baixou um reel em 360x640; os formatos "1/2/3" (mp4 completo) do mesmo reel vinham em 720x1280. Conferir a resolução depois de baixar e, se vier baixa, listar com `-F` e pegar o mp4 completo. No zsh, `set -- $var` não separa palavras: laço de pares (código + nome) rodar com `bash -c`.

- 30/11/2026: três agentes/tarefas na mesma conta (mineração de frases, validação de 44 influenciadores e agendamento) rodaram ~2 h sem 429, com ≥ 8–10 s entre páginas e cada um na sua aba.
