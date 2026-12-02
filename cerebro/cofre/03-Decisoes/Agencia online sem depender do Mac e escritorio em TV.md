---
tipo: decisao
projetos: [Agencia IA Dream]
tags: [infraestrutura, remoto, escritorio-3d, tv, tailscale]
criado: 2026-11-14
atualizado: 2026-11-14
resumo: CEO quer a Agência online sem depender do Mac e o escritório 3D em outra tela/TV; diagnóstico e opções (Mac sempre ligado + Remote Control, máquina dedicada, nuvem; servidor na rede local, Tailscale, Cloudflare Tunnel) — aguardando OK
---
# Agência online e escritório em outra tela

- Pergunta do CEO (14/11/2026): como deixar a Agência online sem depender do Mac para pedir demandas de qualquer lugar; e como mostrar o escritório 3D (localhost:5173) em TV/outro computador.
- Dependências do Mac: ffmpeg/Whisper/render 4K e HD externo, Chrome logado no Instagram, WhatsApp desktop, tarefa agendada das 17:30 (app aberto), servidor do escritório. Nuvem total é trabalhosa e arriscada (login do Instagram, WhatsApp, vídeo).
- Recomendação: (1) Mac sempre ligado e sem dormir + Remote Control do app Claude (já testado); (2) máquina dedicada 24 h se a Máquina das 4:00 virar rotina; nuvem só depois.
- Escritório em outra tela: servidor.mjs escuta só 127.0.0.1:5173 (linha ~266); mudar para a rede local permite abrir em http://<IP do Mac>:5173 (IP atual visto: 192.168.3.79, pode mudar). Fora de casa: Tailscale (privado, recomendado) ou Cloudflare Tunnel (link público: exige senha, pois a tela mostra tarefas/nomes de clientes). Página estática não serve: os dados vêm de eventos.jsonl no Mac. Tailscale e cloudflared já estão instalados no Mac.
- Pendente: OK do CEO para alterar o servidor (rede local/senha), configurar Mac para não dormir e Tailscale; saber qual TV/aparelho.
Ver [[Remote Control e envio de arquivos ao celular]], [[Escritorio 3D com Three.js]].

## Tailscale (14/11/2026)
- CEO decidiu seguir com Tailscale. Verificado: o app NÃO está instalado (/usr/local/bin/tailscale é um atalho quebrado para /Applications/Tailscale.app). Homebrew tem o cask `tailscale-app` 1.104.6.
- Plano: instalar pelo Homebrew (precisa OK do CEO; pode pedir senha de administrador) → CEO cria/entra na conta (grátis; eu não digito senha) → `tailscale serve` para a porta 5173 (privado na tailnet, sem alterar o servidor nem abrir à internet) → instalar Tailscale no celular/TV → testar de fora (4G).
- Aguardando o OK do CEO para instalar.
