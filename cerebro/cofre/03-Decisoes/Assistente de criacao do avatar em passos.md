---
tipo: decisao
projetos: [Avatar]
tags: [clone-studio, ux, onboarding, heygen]
criado: 2026-11-17
atualizado: 2026-11-17
resumo: CEO pediu o fluxo de criação de avatar no formato do HeyGen (Aparência → Movimento → Voz → Avatar) — construído em /clone/criar com telas próprias, importação do HeyGen e personagens
---
# Assistente de criação do avatar em passos

Pedido do CEO em 17/11/2026 ("construa todo esse fluxo"), a partir dos prints do app do HeyGen. No [[Avatar]]:
- `/clone/criar`: Quem é este avatar? (eu / personagem / importar) → Aparência (foto, dicas em carrossel, câmera) → Movimento (~45 s, moldura do rosto, texto na tela, consentimento rosto+voz) → Voz (clonar do áudio da gravação, comparar ElevenLabs × HeyGen) → Avatar (etapas reais, sem % inventada; prévia, nota 1–5, aprovar).
- Página do avatar no formato do HeyGen (foto redonda, "Usar em um vídeo", próximas etapas, abas Aparência/Voz/Movimento).
- Regra: inspirar o fluxo, mas com telas/textos/ilustrações próprias — nunca copiar imagens do HeyGen.
- Personagem só fictício (checkbox obrigatório); importar exige consentimento próprio.
- Técnica: foto vira look de foto no mesmo grupo, animada com `avatar_v` + `reference_look_id` do twin ([[HeyGen API v3 Digital Twin]]). Migração 0004_wizard.sql.
