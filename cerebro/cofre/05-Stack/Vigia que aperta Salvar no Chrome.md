---
tipo: stack
projeto: Agencia IA Dream
---
# Vigia que aperta "Salvar" no Chrome (downloads automáticos)
- Problema (16/11/2026): ao baixar imagens do Gemini web, o Chrome do CEO abre a janela nativa "Salvar Como" (macOS) e espera clique; a pasta de downloads do Chrome também apontava para volume inexistente (/Volumes/0=9/Download), por isso o botão Baixar "não gravava".
- Solução: `ferramentas/youtube/auto-salvar-chrome.sh` (loop a cada 2 s; osascript/System Events): se existir folha (sheet) no Chrome com "grupo de divisores"/"splitter group", define o Chrome em primeiro plano e aperta Return (botão padrão Salvar → pasta Downloads). Rodar: `nohup bash ferramentas/youtube/auto-salvar-chrome.sh > /tmp/auto-salvar-chrome.log 2>&1 &`; parar: `pkill -f auto-salvar-chrome.sh`; ver: `cat /tmp/auto-salvar-chrome.log`.
- Detalhes: Acessibilidade já concedida ao app (mesma usada no envio de WhatsApp). Não dá para achar o botão "Salvar" direto (aninhado; `entire contents` trava) — usar o Return. Só vale com Mac ligado e Chrome aberto; religar após reiniciar o Mac. Alternativa definitiva (não feita): em chrome://settings/downloads desligar "Perguntar onde salvar cada arquivo" e apontar para ~/Downloads.
- Ver [[Recebedor local de imagens do YouTube]], [[Canal YouTube Historias que Ninguem Conta]] e [[Agencia IA Dream]].

- Extensão Claude in Chrome cai quando o Mac entra em repouso (noite de 16→17/11/2026): antes de trabalho longo pelo navegador chamar `request_keep_awake` (until session_idle) e, ao cair, reabrir `open -a "Google Chrome" --args --profile-directory=Default <url>`; o agente deve rechecar list_connected_browsers 2–3x (60 s) antes de desistir.
- Para trabalho noturno: `request_keep_awake` NÃO bastou (Mac dormiu 02:45–03:46); usar `(nohup caffeinate -dimsu -t 21600 >/dev/null 2>&1 &)` (6 h). Tampa fechada ainda dorme.
- CAUSA REAL das quedas noturnas (17/11/2026): tampa do MacBook fechada (AppleClamshellState=Yes) — o Mac dorme mesmo com caffeinate/keep_awake. Checar: `ioreg -r -k AppleClamshellState -d 4 | grep AppleClamshellState`. Solução: tampa aberta e na tomada, ou o CEO rodar `sudo pmset -a disablesleep 1` (desfazer com 0).
