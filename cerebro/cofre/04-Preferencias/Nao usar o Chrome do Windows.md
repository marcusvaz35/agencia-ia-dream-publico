---
tipo: preferencia
projetos: [Agencia IA Dream]
tags: [preferencia, chrome, navegador]
criado: 2026-11-14
resumo: Quando o único Chrome conectado for um computador Windows (não o Mac), o CEO pediu para NÃO usar — usar só o Chrome do Mac ou o navegador do app
---
# Não usar o Chrome do Windows
- 14/11/2026: `list_connected_browsers` mostrou só "Browser 1" (Windows, isLocal false). Perguntado, o CEO respondeu "Não, use o Mac".
- Regra: antes de usar Claude in Chrome, conferir a plataforma; se não for o Mac, não usar — pedir para reconectar o Chrome do Mac ou entrar no navegador do app.
- Para trazer o Chrome do Mac: `switch_browser` (pede "Connect" em todos os Chrome com a extensão); se responder "No other browsers available", a extensão do Mac está offline ou em outra conta — o CEO precisa abrir o painel do Claude no Chrome do Mac e entrar com a conta do app.
- 14/11: no Mac a extensão (id fcoeoabgfenejglbffodgkkbkcdhcgfn) só está no perfil **Default ("Marcus")**; o Chrome tem vários perfis (Trabalho, Cheirin, Escola…). Se o CEO disser que "a extensão sumiu", é outro perfil aberto → trocar para "Marcus" ou instalar no perfil atual. Conferir: `ls ~/Library/Application Support/Google/Chrome/*/Extensions/fcoeoabgfenejglbffodgkkbkcdhcgfn`.

Projetos: [[Agencia IA Dream]]
- 14/11/2026: os rótulos "Browser 1/2" TROCAM entre conexões — identificar o Chrome do Mac pela plataforma (macOS / "neste computador"), nunca pelo número.
