---
name: edit-motion-render
description: "Constrói e renderiza cada animação aprovada no plano com o HyperFrames (1080x1920, 30 fps), por item ou por trecho, e confere os arquivos. Use em /edit-motion-render, após o edit-motion-mapa (e assets)."
---

# edit-motion-render

Constrói cada animação aprovada e renderiza. A etapa mais longa.

- **Lê:** `motions` (plano aprovado), perfil (`identidade.md`, `estilo-motion.md`, `catalogo.md`), `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/oficio-motion.md`, `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/hyperframes.md`; skills `hyperframes`, `hyperframes-cli`, `hyperframes-registry` (~450 blocos), `motion-agencia`, `media-use`.
- **Escreve:** renders em `Renders/motion/moNN_v01.*` (transparência quando for sobreposição), bloco `motions` (arquivo, versão, eventos de som).
- **Próximo passo:** `/edit-camera` (se usa) ou `/edit-sfx` / `/edit-entrega`.

## Ofício
- Por item: conceito, storyboard, texto, formato, gatilhos, intenção da câmera. Tempo 0 = início do item na sequência; gatilho em `tempo_da_palavra − início`.
- Tela cheia: cena completa com câmera virtual em micro-movimento, chegada já em movimento e saída própria (direção marcada). Sobreposição: fundo transparente.
- Eventos para o som anotados na construção.
- Conferir: `check`, snapshots dos momentos-chave, olhar os quadros. Renderizar em fila, em segundo plano, com versão no nome. Conferir arquivo: resolução, taxa, nº de frames = duração, transparência, última letra de palavra com gradiente.
- Por trecho: só itens que COMEÇAM nele; cada trecho lê os anteriores para não repetir fórmula.
- Feedback geral de qualidade ("básico", "amador") pede REFAZER (reler referências, nova direção em uma frase), não retocar. O CEO avalia acabamento (tipografia, animação, easing): comparar lado a lado com a referência antes de entregar.
- Fixar a versão do HyperFrames neste vídeo (`ferramentas` no estado). Música/efeitos só com licença livre.

## Revisão
Por número ("mo04 mais lento", "mo07 tira"): ajustar só os citados, versão nova. Se mexeu na duração, mudar no plano e registrar de novo. Na aprovação: padrão que se repetiu vira item do `catalogo.md`; elemento bom vira peça-base. `--etapa motion_render=aguardando_aprovacao` → `concluido`.


## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto; nada vai ao ar sem o OK do CEO.
- Falar com o CEO em português, curto.
