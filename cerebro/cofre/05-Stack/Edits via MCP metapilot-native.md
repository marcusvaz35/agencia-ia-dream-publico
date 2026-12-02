---
tipo: stack
projeto: Agencia IA Dream
data: 2026-11-14
---
# Edits via MCP metapilot-native
- CEO quer que os editores usem o Edits nas edições. MCP `metapilot-native` (http, servidor local 127.0.0.1:19501/mcp, escopo user, cabeçalho de autorização — chave NÃO registrada aqui).
- Só funciona com o app/servidor local rodando no Mac; ferramentas aparecem em sessão nova do Claude Code.
- Ferramentas de edição (~250: addMedia, setAspectRatio, autoReframe, findPauses, trim/splitClip, setVoiceEnhance, loudness, generateCaptions, setCaptionStyle, editCaption, addText, sampleFrames, setExportSettings, export, exportStatus) só aparecem com um projeto aberto (`newProject`/`openProject`); na tela inicial só há navegação. Projeto novo vazio é descartado sozinho ao fechar.
- 14/11/2026: ligado ao `editor-viral-podcast` como motor obrigatório (ver [[Cortes de podcast sempre no Edits]]). Palestras e vídeo do carro ainda não.
- Se o app Edits estiver FECHADO quando a sessão do Claude abre, o MCP falha (ECONNREFUSED) e NÃO reconecta na mesma sessão (abrir o app depois não adianta; `claude mcp list` em outro processo mostra Connected). Abrir o Edits ANTES de iniciar a conversa. Subagentes herdam as ferramentas da sessão, então também ficam sem Edits.
- 23/11/2026: com o Edits fechado, a sessão mostra `metapilot-native` com ECONNREFUSED. `open -g -a Edits` abre o app e a porta local 19501 volta a responder, mas a sessão pode continuar "failed" e sem as ferramentas. O agente não reconecta esse servidor: o CEO usa `/mcp` > Reconnect ou abre uma sessão nova. Abrir o Edits antes de iniciar a sessão de cortes.
- 23/11/2026 (confirmado): mesmo depois de o CEO reconectar, a sessão seguiu "failed", enquanto `claude mcp list` em outro processo mostrou Connected. Solução: abrir sessão nova com o Edits já aberto e passar o plano salvo no projeto.
