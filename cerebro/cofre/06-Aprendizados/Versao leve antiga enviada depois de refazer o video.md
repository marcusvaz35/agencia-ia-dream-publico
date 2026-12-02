---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [video, entrega, video-pronto, leve, conferencia]
criado: 2026-11-29
atualizado: 2026-11-29
resumo: O video-pronto.mjs só criava a versão leve se ela não existisse — ao refazer um vídeo com o mesmo nome, o CEO recebeu a prévia ANTIGA e achou que a correção não tinha sido feita; corrigido para refazer a leve quando o vídeo é mais novo
---
# Versão leve antiga enviada depois de refazer o vídeo

- **29/11/2026:** corrigi as aspas do selo verde e refiz 8 reacts com o mesmo nome de arquivo. O `video-pronto.mjs` só criava `<vídeo>-leve.mp4` quando ela não existia, então manteve as leves antigas.
  - Enviei as leves antigas e o CEO viu as aspas ainda fora do quadrado. Ele reclamou de novo: "as aspas ainda não estão corrigidas".
- **Correção:** o `video-pronto.mjs` agora refaz a leve quando o vídeo original é mais novo que ela (mtime).
- **Como evitar:**
  - antes de mandar a leve ao CEO, conferir um quadro DA LEVE, não do original;
  - ao refazer com o mesmo nome, comparar as datas (`[ leve -ot original ]`).
- Ver [[React do Edu em tela dividida com gancho e CTA]] e [[Agencia IA Dream]].
