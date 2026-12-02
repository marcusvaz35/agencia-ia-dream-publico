---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, pdf, chrome, entrega]
criado: 2026-12-02
atualizado: 2026-12-02
resumo: PDF feito pelo Chrome headless sai com a marca com.apple.quarantine; se o CEO disser que não abre, provar que o arquivo está inteiro, regravar uma cópia limpa e mandar para ver na tela, com as páginas em imagem de reserva
---
# PDF gerado pelo Chrome com marca de quarentena

- **O que houve (02/12/2026):** o CEO disse "nao quer abrir o pdf" sobre o guia dos influenciadores (12 páginas, 2 MB). O arquivo estava inteiro, com `%PDF-1.4` no começo e `%%EOF` no fim, e o PyMuPDF abriu tudo sem conserto. Ele tinha a marca `com.apple.quarantine` do Chrome, que o gerou.
- **O que fazer:**
  - regravar com PyMuPDF: `uv run --with pymupdf python`, `doc.save(..., garbage=4, deflate=True)`, que também deixa o arquivo menor;
  - tirar as marcas com `xattr -c`;
  - mandar com `display: render`, para abrir na tela;
  - gerar as páginas em PNG (`get_pixmap(dpi=110)`) como reserva para o celular.
- Ver [[Agencia IA Dream]].
