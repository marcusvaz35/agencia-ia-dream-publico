---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [claude, login, escritorio, headless]
criado: 2026-11-16
atualizado: 2026-11-16
resumo: `claude -p` fora do app falha com "OAuth session expired and could not be refreshed" — precisa `claude auth login` no Terminal; isso também quebra o botão Fazer pedido do escritório 3D
---
# Claude headless pede login novo

- 16/11/2026: `claude -p … --agent editor-viral-podcast` (mesmo método do botão "Fazer pedido" do escritório) respondeu `Failed to authenticate: OAuth session expired and could not be refreshed`.
- Solução: o CEO roda `claude auth login` uma vez no Terminal (a senha/login é dele). Depois o botão e execuções `claude -p` voltam.
- Como evitar perda de tempo: se a tarefa precisa do MCP do Edits e a sessão atual não o tem, preparar tudo (pedido em arquivo, transcrição, plano) e pedir ao CEO para abrir conversa nova com o Edits aberto.

Ver [[Edits via MCP metapilot-native]].
Projetos: [[Agencia IA Dream]]
- Rodar headless com env limpo: `env -i HOME="$HOME" PATH="$PATH" USER="$USER" CLAUDE_PROJECT_DIR="$PWD" nohup ~/.local/bin/claude -p "$(cat pedido.md)" --agent <agente> --permission-mode auto --output-format text < /dev/null > log 2>&1 &`. Dica: o pedido longo vai num arquivo; após `claude auth login` no Terminal do app (run_in_terminal abre a aba; o CEO só autoriza no navegador), a execução funciona. `auth status` no Bash do app pode mentir com `env -i`.
