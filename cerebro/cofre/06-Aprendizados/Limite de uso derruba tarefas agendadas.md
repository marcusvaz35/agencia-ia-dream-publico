---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [tarefas-agendadas, limite-de-uso, rotina]
criado: 2026-11-16
atualizado: 2026-11-16
resumo: O limite de uso de 5 horas do Claude derrubou a tarefa das 17:30 (gancho do dia) — sessões longas com vários agentes gastam a cota; conferir list_task_runs e ter plano B
---
# Limite de uso derruba tarefas agendadas

- 15/11/2026: a tarefa `gancho-do-dia-eduardo` (17:30) falhou com "You've hit your 5-hour limit"; o pacote do dia seguinte não foi gerado, e o CEO pediu o texto às 07:30 de 16/11.
- Causa: sessão longa com muitos subagentes em paralelo (mineração, montagem, kit, auditoria) consumiu a cota; a tarefa agendada roda na mesma conta.
- Como evitar: antes de rotinas fixas (17:30), checar `mcp__scheduled-tasks__list_task_runs`; se a cota estiver apertada, adiantar o pacote do dia seguinte; em falha, gerar na hora no formato do `carro/whatsapp/MODELO-com-teleprompter.txt`. A retomada de agente após o limite é por SendMessage (o trabalho parcial fica salvo).

Ver [[Gancho e tema diario do video do carro]].
Projetos: [[Agencia IA Dream]]
