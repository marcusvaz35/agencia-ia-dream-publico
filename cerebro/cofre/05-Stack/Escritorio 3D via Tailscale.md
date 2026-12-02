---
tipo: stack
projetos: [Agencia IA Dream]
tags: [tailscale, escritorio-3d, remoto, rede-privada]
criado: 2026-11-14
atualizado: 2026-11-20
resumo: Escritório 3D acessível de outros aparelhos pelo Tailscale: http://<IP-tailscale>:5173; servidor escuta 127.0.0.1 + IP 100.64.0.0/10 (nunca 0.0.0.0); tailscale serve exige ativar no admin; rotinas automáticas (launchd/caffeinate) pendentes de OK
---
# Escritório 3D via Tailscale

- 14/11/2026: CEO instalou o Tailscale (cask tailscale-app) e entrou na conta; Mac `macbook-air-de-marcus`, IP privado 100.77.211.69 (pode mudar; conferir com `tailscale ip -4`).
- escritorio/servidor.mjs agora escuta em 127.0.0.1 e também no(s) IP(s) 100.64.0.0/10 da máquina (Tailscale); nunca em 0.0.0.0, então a rede do Wi-Fi e a internet não alcançam (testado: 192.168.3.79:5173 falha). É somente leitura (arquivos estáticos + /estado). Backup: escritorio/antigo/servidor-antes-tailscale.mjs.
- Abrir em qualquer aparelho com Tailscale na mesma conta: http://100.77.211.69:5173. `tailscale serve --bg 5173` (https) exige ativar o recurso no admin (https://login.tailscale.com/f/serve?node=…): opcional.
- Pendente: instalar Tailscale no celular/TV; teste de fora (4G); rotinas automáticas (LaunchAgent do servidor e `caffeinate -s -i` para o Mac não dormir na tomada) — bloqueadas pelo classificador (configuração permanente), aguardam OK explícito do CEO. Sem elas o servidor só roda enquanto a sessão/o Mac estiverem ativos.
- Lição: o atalho /usr/local/bin/tailscale existia sem o app (quebrado) — conferir `tailscale version` antes de afirmar que está instalado. Ver [[Agencia online sem depender do Mac e escritorio em TV]].
- 20/11/2026: o servidor agora roda sempre (LaunchAgent `com.agenciadream.escritorio`) e confere a cada 20 s se há IP Tailscale, abrindo ou fechando o endereço sozinho. Ligar o Tailscale depois basta, sem reiniciar. Se o link não abrir: `tailscale status` (pode estar "stopped" → `open -a Tailscale; tailscale up`), `lsof -nP -iTCP:5173 -sTCP:LISTEN` deve mostrar 127.0.0.1 e 100.77.211.69. O Mac precisa estar acordado; o "Launch at login" do Tailscale é escolha do CEO no app. Backup `escritorio/antigo/servidor-antes-tailscale-automatico.mjs`.
- 22/11/2026: confirmado o roteiro. Quando o CEO troca de internet e o link não abre, normalmente o Tailscale do Mac está "stopped".
  - `open -a Tailscale; tailscale up` resolve, e em até ~20 s o servidor passa a escutar em 100.77.211.69:5173 sem reiniciar.
  - O outro aparelho também precisa estar com o Tailscale ligado na mesma conta.
- 22/11/2026 (2ª troca de rede): o Tailscale do Mac se manteve ligado. Se o link não abre no outro aparelho com o Mac respondendo, o problema é o Tailscale desligado no outro aparelho (o PC Windows "marcus", 100.85.4.76).
