---
tipo: decisao
projetos: [Avatar]
tags: [arquitetura, integracoes, honestidade]
criado: 2026-11-17
atualizado: 2026-11-17
resumo: No Clone Studio nenhum resultado de API é simulado; chaves só no servidor; módulos futuros mostram página honesta da fase, sem botões falsos
---
# Clone Studio sem resultados simulados

Decidido em 2026-11-17, a pedido do CEO, na especificação do [[Avatar]]:
- Status de clone/voz/vídeo vêm só da resposta real do provedor (gravados em `render_jobs`).
- Chaves de API só em variáveis de ambiente do servidor; a tela Integrações mostra apenas "configurada / precisa configurar".
- Cada provedor entra por um adaptador (`src/lib/providers/types.ts`) para poder trocar depois.
- Telas de fases ainda não feitas mostram o que virá e em qual fase, sem botão que não funciona.
- Clonagem exige registro de consentimento; terceiro só com termo de autorização anexado.
