---
tipo: stack
projetos: [Agencia IA Dream]
tags: [site, github, publicacao]
criado: 2026-11-23
atualizado: 2026-11-23
resumo: Como publicar uma página HTML simples no GitHub Pages pelo gh do Mac, sem vazar e-mail nem subir arquivos ._ do HD externo
---

# Publicar página simples no GitHub Pages

- 23/11/2026, biblioteca "Códigos de Imagem" de [[Agencia IA Dream]]: o CEO não achou a opção de link público do Artifact. O `gh` já estava logado no Mac, e o Pages resolveu sem conta nova nem custo. O site respondeu em cerca de 30 s.
- Só publicar com o OK do CEO, avisando antes que o nome da conta aparece no link e que o código fica público.
- Artifact não serve direto: ele recebe um esqueleto ao publicar. Na versão independente, incluir doctype, `lang`, charset, viewport e `[hidden]{display:none!important}`, senão filtros com `hidden` param de esconder fichas.
- Montar o repositório fora do HD externo e adicionar arquivo por arquivo, porque o HD cria arquivos `._*`.
- Fazer o commit com o e-mail `ID+usuario@users.noreply.github.com`, para não expor o e-mail pessoal.
- Ativar: `gh api -X POST repos/<dono>/<repo>/pages -f 'source[branch]=main' -f 'source[path]=/'`. Incluir `.nojekyll`.
- Conferir no link real, sem login: busca, filtros, copiar e largura de celular.
