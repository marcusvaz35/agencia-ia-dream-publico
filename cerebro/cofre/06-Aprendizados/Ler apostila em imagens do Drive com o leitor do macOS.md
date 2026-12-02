---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [ocr, google-drive, apostila, vision, swift]
criado: 2026-11-30
resumo: Material em páginas PNG no Drive - o conector devolve texto vazio; a pasta sincronizada no Mac e um leitor Vision em Swift (SDK 26.5) leram 136 páginas em 4,5 min
---
# Ler apostila em imagens do Drive com o leitor do macOS
- O conector do Drive (`read_file_content`) devolve **texto vazio** em PNG só de imagem, e listar 136 arquivos estoura o limite da resposta.
- Antes de baixar, ver se a pasta está sincronizada: `~/Library/CloudStorage/GoogleDrive-…/Meu Drive/`.
- Leitor: programa curto em Swift com `VNRecognizeTextRequest` (pt-BR, accurate). O SDK 27 do Mac não casa com o compilador 6.3; compilar com `-sdk /Library/Developer/CommandLineTools/SDKs/MacOSX26.5.sdk`. Já existe um pronto em `~/.editor-video/bin/ocr_vision`.
- Resultado: 136 páginas em 4 min 35 s, texto bom; páginas de capa e letras deformadas saem com ruído.
- Material de terceiro com direitos reservados: guardar só resumo em palavras nossas, uso interno. Ver [[Todo conteudo passa pelo metodo PAE]].

Projetos: [[Agencia IA Dream]]
