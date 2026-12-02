---
tipo: preferencia
projetos: [Agencia IA Dream]
tags: [whatsapp, formato, pacote-do-carro, ganchos]
criado: 2026-11-13
resumo: O pacote de gancho e tema vai SEMPRE para o contato do próprio CEO no WhatsApp ("Marcus Alves (Você)"), bem organizado, com espaço entre tema e gancho
---
# Mensagem do pacote no WhatsApp

- CEO (13/11/2026): depois de ver o rascunho chegar no chat "Marcus Alves (Você)" do WhatsApp (✔✔ entregue), pediu: "mande SEMPRE para esse contato, e mande mais organizado, com espaço entre o tema e o gancho para ficar melhor visível."
- Formato: cabeçalho em negrito (dia/hora/pilar), linha divisória entre blocos, blocos separados por linha em branco — 📌 TEMA · 🎣 GANCHO (+ alternativa falada e escrita) · 🎬 ROTEIRO (1/2/3 + CTA) · ⭐ OPÇÃO B (tema do momento) — com `*negrito*`/`_itálico_`. Modelo: `entregas/clientes/eduardo-schroeder/carro/whatsapp/2026-11-14.txt`.
- Como enviar: `ferramentas/whatsapp-abrir.sh <arquivo>` abre o WhatsApp do Mac com o rascunho (deep link `whatsapp://send`); com `WHATSAPP_PARA` (número do próprio CEO, só dígitos, em `~/.maquina-4h/segredos.env`) abre direto no chat dele; o CEO aperta Enter (não há como enviar sozinho sem Computer use/API oficial).
- Relacionado: [[Gancho e tema diario do video do carro]], [[Remote Control e envio de arquivos ao celular]].

Projetos: [[Agencia IA Dream]]

- **Atualização 13/11 (tarde):** teste do envio SEM clicar funcionou (WhatsApp abre no chat do CEO via `WHATSAPP_PARA` + Enter por Acessibilidade). Rotina diária passou para **17:30** (tarefa agendada `gancho-do-dia-eduardo`, cron `30 17 * * *`, ~17:39 pela escala do sistema) e envia sozinha: `ferramentas/whatsapp-enviar-auto.sh <arquivo>` + reserva no Claude do celular (`SendUserFile` proativo). Se o Mac estiver bloqueado/dormindo ou o WhatsApp deslogado, o envio falha (registrar, não trocar de chat). Pacote de 14/11 enviado automaticamente por esse caminho.
