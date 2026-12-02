---
name: edit-cortes
description: "Faz o primeiro corte limpo e o gancho: escolhe takes, tira erros, respiros e muletas, monta a narrativa (só reordena se precisar) e confere no portão. Use em /edit-cortes, após o edit-preparar."
---

# edit-cortes

Entrega o corte base (sem zoom, animação ou efeito). Para palestras, podcasts e reacts é o coração do trabalho.

- **Lê:** estado (`transcricao`, `notas_edicao`, `midia`), `briefing.md`, perfil `estilo-cortes.md` e `identidade.md`; notas 🧠 do tipo (`Video do carro 0830`, `Palestras so legenda e com contexto`, `Montagem narrativa fora de ordem`, `conhecimento/podcast-tela-dividida-reacao.md`, `edicao-narrativa-e-persuasao.md`).
- **Escreve:** bloco `cortes` (versão, segmentos por id `s001`, marcadores), `_CLAUDE/cortes/` e o vídeo do primeiro corte em `Renders/<nome>_corte_v01.mp4`.
- **Próximo passo:** `/edit-motion-mapa` (explicativo/reel) ou `/edit-entrega` (palestra/podcast/react).

Se `preparar` não estiver `concluido`, pare e sugira terminá-lo.

## Ofício (guia: `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/etapa-cortes.md`)
- Leia por frase, decida por frase. Escolha o take: nota de edição → último take completo → anterior limpo; marque o outro quando houver dúvida. Corte entre ideias, nunca no meio da frase. Na dúvida, não corta e marca.
- **Gancho** nos 1–3 s: a frase mais forte vai para o começo sem mudar o sentido (modelos em `conhecimento/ganchos/modelos-de-gancho-falado.md`). Headline conforme `identidade.md`.
- **Respiros:** nenhum ≥ 0,25 s (0,2 s no carro 08:30); cortar "éééé", "então", "iiii", começos falsos. Bordas ajustadas pela energia do áudio (corte por onda: `~/.claude/skills/editor-video/helpers/`, `corte_por_onda.py`, `respiros.py`); folga ~0,1 s; nunca rodar o ajuste de bordas sobre corte já revisado.
- **Palestra:** 75–120 s com a ideia completa; arco gancho → problema → virada → prova → conclusão; reordenar só se realmente precisar e nunca criar/atribuir fala; relatar a ordem usada.
- **React do Marcus:** se há `fala_abertura`, ela vem primeiro com o vídeo de cima PAUSADO no 1º quadro; depois o minerado; variar entre vídeos com fala e só reação; reação de trecho diferente em cada vídeo. Montador: `entregas/clientes/marcus/react/_fonte/montar_react_edicao.py`.
- **Tela dividida de podcast:** alternar cheia/dividida, reação só com boca fechada, áudio só do entrevistado.
- Marcadores (dúvida de take, hesitação, nota, sugestão, alerta) ancorados no tempo da origem.
- Depois de aprovado, o corte TRAVA; se mudar depois do plano de animação ou da câmera, avisar que precisam ser recalculados.

## Passo a passo
1. Status/pendências. 2. Ler a transcrição por frase e as notas. 3. Propor o arco e o gancho (uma linha cada). 4. Escrever segmentos e marcadores no estado. 5. Renderizar o corte (ffmpeg, 1080x1920, 30 fps, bt709, −14 LUFS; versão cheia oficial). 6. Portão: `uv run --directory ~/.claude/skills/editor-video python helpers/portao.py <vídeo>` para Reels (palestra/YouTube usam as checagens equivalentes; texto do cenário pode reprovar à toa: conferir à mão). 7. `--etapa cortes=aguardando_aprovacao`.

## Resumo no chat
Duração bruto → corte, ordem usada, gancho escolhido, marcadores por tipo, resultado do portão e caminho do arquivo. Envie ao CEO só a prévia leve quando precisar mostrar.

## Revisão e aprovação
Pelo tempo do corte ou id; converter para o tempo da origem pela lista de segmentos; versão nova a cada rodada. Aprovado: `concluido`, aprendizados anotados, sugerir `/clear` e `/editar`.


## Regras comuns
Antes de começar, leia `~/.claude/skills/editar/regras-comuns.md` (uma vez por sessão).

## Regras
- Nunca mover, renomear ou apagar arquivos do projeto; nada vai ao ar sem o OK do CEO.
- Falar com o CEO em português, curto.
