---
name: edit-entrega
description: "Fecha o vídeo: render final 1080x1920/30 fps/bt709, loudness −14 LUFS, portão de conferência, prévia leve, aviso ao CEO (video-pronto.mjs) e legenda de Instagram em rascunho. Nada é postado. Use em /edit-entrega, após a última etapa do vídeo."
---

# edit-entrega

Entrega o vídeo pronto (como o CEO revisa sem programa). Não posta, não agenda.

- **Lê:** estado (corte/motion/câmera/sfx aprovados), perfil `identidade.md`, `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/entrega-no-editor.md` (caminho "vídeo pronto"), `conhecimento/edicao-video.md`, notas 🧠 do cliente (legenda de Instagram, crédito do criador, zona segura).
- **Escreve:** arquivo CHEIO oficial em `entregas/clientes/<cliente>/videos/AAAA-MM-DD/`, prévia leve (só para ver), `_CLAUDE/entrega.md` (medidas, portão, pendências), rascunho de legenda em `entregas/clientes/<cliente>/legendas/`.
- **Próximo passo:** CEO aprova; quem posta/agenda é o social-media com OK explícito.

## Passo a passo
1. Montar o render final: 1080x1920, 30 fps, bt709 (`color_transfer`), H.264, áudio −14 LUFS (YouTube −16), pico ≤ −1 dBTP; medir `ebur128` de verdade no arquivo final (depois do AAC).
2. **Portão** para Reels: `uv run --directory ~/.claude/skills/editor-video python helpers/portao.py <vídeo>` (reprova à toa texto do cenário/da metade minerada: declarar e conferir à mão). Zona segura x ≥ 140, y 230–1530; sem respiro ≥ 0,25 s; gancho nos 1–3 s; grafia ("Cheirin Bão"); nada de @ do criador na tela.
3. Conferir quadros (início, meio, fim) e o pedido literal do CEO; dados sensíveis só com autorização.
4. Prévia leve (CRF 26, ~2 Mb/s) SÓ para mostrar; **nunca publicar a leve**.
5. Aviso: `node ferramentas/video-pronto.mjs "<vídeo>" "<cliente>" "<horário/tipo>" "<descrição>"` (cópia em `VIDEOS-PRONTOS/`, linha em `PARA-APROVAR.md`, notificação e feed do escritório).
6. Legenda de Instagram (rascunho): 1ª linha = gancho, voz do cliente, 1 chamada para comentar, poucas hashtags, crédito do criador em reacts. Pendências do CEO listadas.
7. `--etapa entrega=aguardando_ceo`; com a aprovação, `concluido`. Depois da aprovação: sugerir `/clear` e `/editar`; o gestor-de-midia confere antes de chegar ao CEO quando houver quadro de demandas.

## Revisão
O CEO corrige pelo chat citando o tempo da entrega; versão nova (`_v02`), nunca sobrescrever; anotar aprendizados no caderno.

## Resumo no chat
O que é, medidas reais (duração, LUFS, pico, formato), resultado do portão, o que o CEO deve olhar, caminho do cheio.


## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto; nada vai ao ar sem o OK do CEO.
- Falar com o CEO em português, curto.
