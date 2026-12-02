---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [agentes, subagente, travamento, diagnostico]
criado: 2026-11-28
atualizado: 2026-11-28
resumo: Subagente em segundo plano pode aparecer como "running" no ListAgents e estar travado há quase 1 h; conferir eventos, processos e arquivos recentes, parar com TaskStop e retomar com SendMessage
---
# Agente em segundo plano pode travar parecendo "rodando"

- **28/11/2026:** o CEO mandou "continue de onde parou". O editor-de-video (v04 dos 4 Hs) e o especialista-ganchos (mineração) apareciam como "running" no ListAgents. Na verdade estavam parados havia ~50 min:
  - nenhum evento de progresso em `escritorio/eventos.jsonl`;
  - nenhum processo de render (hyperframes, chrome-headless, ffmpeg) rodando;
  - nenhum arquivo novo, nem no projeto (`~/Movies/agencia-4hs/`) nem em `entregas/`.
- **Como diagnosticar:**
  - converter para horário o `t` dos últimos eventos de `eventos.jsonl` (são milissegundos);
  - ver os processos com `ps aux | grep -E "hyperframes render|chrome-headless|ffmpeg"`;
  - procurar arquivos recentes com `find ... -mmin -100`.
- **Como destravar:** `TaskStop` no agente e depois `SendMessage` para ele com o estado encontrado. Ele retoma com todo o contexto.
  - Para a mineração, pedir que pegue abas novas no Chrome (`tabs_context_mcp`) e grave cada item validado assim que validar.
- **Para evitar:** nos pedidos aos agentes, exigir gravação aos poucos (arquivo parcial) e progresso a cada etapa. Assim dá para ver quando param.
- **Variação (mesmo dia):** o agente para com "esperando o próprio trabalho de fundo", mas nenhum processo de render está vivo (o render em segundo plano morreu ou nem começou). Saída: mandar rodar o render em PRIMEIRO PLANO, com timeout alto, e avisar o erro se houver.
- Ver [[Agencia IA Dream]].
- **29/11/2026, Mac em repouso:** o especialista-frases falhou com "Your computer went to sleep mid-response" quando ia gravar o arquivo final (13/15). Retomado com SendMessage, ele terminou do ponto em que parou.
  - O pedido para manter o Mac acordado (`request_keep_awake`) foi NEGADO pelo classificador do modo automático. Não contornar (por exemplo, com `caffeinate`): pedir ao CEO para deixar o Mac sem repouso durante trabalhos longos.
  - Sinal no log: `pmset -g log | grep -E "Entering Sleep|Wake from"` mostra "Using Batt"; na bateria o Mac volta a dormir em minutos (DarkWake). Pedir para gravar o resultado num único Write, logo que der.
