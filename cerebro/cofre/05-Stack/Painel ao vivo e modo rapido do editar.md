---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, edicao, painel, velocidade, skill]
criado: 2026-11-18
resumo: Painel "Estúdio de edição ao vivo" (localhost:5180, lê _CLAUDE/projeto.json + eventos.jsonl) e modo rápido /editar rápido (rapido.py novo/finalizar) para o carro 08:30, com 2 decisões do CEO
---
# Painel ao vivo (REMOVIDO) e modo rápido do /editar
- **18/11/2026: o CEO mandou retirar o painel ("não é o que eu queria").** Servidor 5180 desligado; código guardado em `ferramentas/edicao/antigo/ao-vivo-removido-2026-11-18/`; referências tiradas de `/editar`, `edit-iniciar`, regras comuns e `rapido.py`. Foi mantido o modo rápido (rapido.py novo/finalizar) e os eventos em `_CLAUDE/eventos.jsonl` só como registro. Pendente: descobrir o que o CEO realmente queria ver.

- Pedido do CEO (18/11/2026) a partir de referências "Claude Editando" (@r07qxo): ver a edição acontecendo em tempo real e edição rápida. Ver [[Ver a edicao ao vivo e edicao rapida]].
- Painel: `ferramentas/edicao/ao-vivo/` (`servidor.mjs` porta 5180 só 127.0.0.1, `painel.html`, `abrir.sh <pasta>`, `atual.json`). Lê o estado real; só mostra eventos que aconteceram (render sem percentual inventado: tempo decorrido). Eventos: `estado.py <pasta> --evento <etapa> "<msg>" --tipo render|ok|aviso|erro --dados JSON`; mudar etapa já emite.
- Modo rápido: `ferramentas/edicao/scripts/rapido.py novo <bruto> --cliente X` (~11–15 s: projeto, painel, HDR→SDR, transcrição, muletas, 3 opções de gancho) e `rapido.py finalizar <pasta> --gancho i-j --headline "…" [--sem-aviso]` (corta, render pelo `carro-0830.py`, −14 LUFS, portão, prévia leve por VideoToolbox, video-pronto, rascunho de legenda). Só o gancho e a aprovação final são do CEO; nada é postado.
- Medido neste Mac (M5): 40 s de vídeo codificam em 25,9 s (libx264 slow), 7,6 s (veryfast), 4,5 s (VideoToolbox).
- Armadilha: rodar o comando longo como `( … ) &` dentro de um shell em segundo plano do Claude Code pode mantê-lo vivo mas confuso; use `run_in_background` direto no comando. O render do carro no teste demorou bem mais que os 34 s do teste anterior (investigar).
- Agentes reais no painel (18/11/2026): o servidor do painel (5180) consulta `http://127.0.0.1:5173/estado` (servidor do escritório 3D, alimentado pelos ganchos do Claude Code: SubagentStart/Stop, Progresso) e mostra quem está trabalhando, a tarefa, o tempo e o progresso REAL (se o agente reportou); nomes de `escritorio/nomes-agentes.json`. Sem o escritório ligado (`node escritorio/servidor.mjs`) o painel avisa em vez de inventar.

Projetos: [[Agencia IA Dream]]
