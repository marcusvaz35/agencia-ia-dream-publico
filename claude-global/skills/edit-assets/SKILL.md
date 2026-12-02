---
name: edit-assets
description: "Busca os arquivos reais que as animações precisam (logos oficiais, ícones, prints de página pública) e mostra em folha de contato numerada. Use em /edit-assets, após o plano do edit-motion-mapa, ou avulso. Pula sozinha se nada faltar."
---

# edit-assets

Busca o que não dá para desenhar em código. Pula se nada faltar; funciona avulsa ("busca o logo do Notion").

- **Lê:** `motions` (lista de assets), pasta `Assets/`, perfil `identidade.md`.
- **Escreve:** arquivos em `Assets/` (SVG quando possível), `_CLAUDE/assets/creditos.md`, atualiza o plano.
- **Próximo passo:** `/edit-motion-render`

## Ofício (guia: `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/etapa-assets.md`)
- Logo: biblioteca local → logos oficiais SVG → Iconify. Ícone: Iconify (uma opção por coleção). Print de site: navegador headless na resolução do vídeo, página pública, sem banner de cookies. Pesquise fontes e licenças atuais antes de escrever o script de busca.
- **Folha de contato numerada** por rodada (opções lado a lado sobre o fundo do vídeo); descarte o claramente errado; recomendação = opção 1; CEO responde por número ("a1 1, a3 2, a4 eu mando").
- Licença: marca oficial sem redesenhar; nunca um "parecido"; ícone CC BY pede crédito (arquivo de créditos para a legenda); nada de tela logada ou de terceiros; imagem sem licença clara não entra. Logo/@ do criador original em reacts não entra.
- Nada de download de fonte não confiável sem listar o nome, a origem e o tamanho ao CEO.

## Resumo no chat
O que entrou (arquivo, fonte, licença), o que faltou e o que o CEO precisa gravar/mandar. `--etapa assets=concluido`.


## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto; nada vai ao ar sem o OK do CEO.
- Falar com o CEO em português, curto.
