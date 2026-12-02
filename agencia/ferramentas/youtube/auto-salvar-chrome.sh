#!/bin/bash
# Aperta "Salvar" sozinho quando o Chrome abre a janela "Salvar Como" de um download (o CEO não precisa aprovar nada).
# Age só em folha (sheet) do Google Chrome com "grupo de divisores" (o painel de salvar do macOS); nunca em outro app.
# Uso: nohup bash ferramentas/youtube/auto-salvar-chrome.sh > /tmp/auto-salvar-chrome.log 2>&1 &    | parar: pkill -f auto-salvar-chrome.sh
while true; do
  r=$(osascript <<'OSA' 2>/dev/null
tell application "System Events"
  if not (exists process "Google Chrome") then return "sem-chrome"
  tell process "Google Chrome"
    repeat with w in windows
      try
        if exists sheet 1 of w then
          set d to description of every UI element of (sheet 1 of w)
          if d contains "grupo de divisores" or d contains "splitter group" then
            set frontmost to true
            delay 0.3
            keystroke return
            return "salvou"
          end if
        end if
      end try
    end repeat
  end tell
end tell
return "nada"
OSA
)
  [ "$r" = "salvou" ] && echo "$(date +%H:%M:%S) apertou Salvar"
  sleep 2
done
