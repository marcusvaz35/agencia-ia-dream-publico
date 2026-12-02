---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [edicao, palestra, qr-code, borrao, opencv]
criado: 2026-11-27
atualizado: 2026-11-27
resumo: Num corte de palestra com QR code grande no telão, o detector do OpenCV não achou o código e o mosaico automático pela textura borrou o rosto do palestrante; a saída é borrar à mão, trecho a trecho, ou o CEO decidir manter
---
# Borrão automático de QR code pega o rosto

- **Caso:** F768, palestrante convidado do X Franchise 5.0, 27/11/2026. O telão alternava entre um slide e um QR code grande, que ficava atrás dele em 3 trechos, inclusive no gancho.
- **O que falhou:**
  - O detector de QR do OpenCV não achou o código, porque ele estava cortado pela borda do quadro e coberto pela pessoa.
  - O mosaico que buscava o QR pela textura borrou o rosto em alguns quadros e deixou faixas do código de fora.
- **Não serve como prova:** o leitor do OpenCV não ler nenhum quadro não prova nada, porque o leitor do celular é melhor.
- **Como aplicar:**
  1. Preferir trechos sem QR legível.
  2. Se não der, perguntar ao CEO se o QR é do próprio palestrante e pode ficar.
  3. Se for para esconder, borrar à mão trecho a trecho e conferir quadro a quadro.
- A opção `borrar_qr` em `ferramentas/palestra/palestra_4k.py` só pode ser usada com conferência quadro a quadro.
- Ver [[Editor de palestras - cortes de impacto]] e [[Agencia IA Dream]].
