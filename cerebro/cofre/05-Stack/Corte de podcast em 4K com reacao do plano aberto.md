---
tipo: stack
projetos: [Agencia IA Dream]
tags: [edicao, podcast, tela-dividida, youtube, 4k, stack]
criado: 2026-11-30
atualizado: 2026-11-30
resumo: Corte de podcast 9:16 em tela dividida feito por script a partir do YouTube em 4K - reações do apresentador saem do plano aberto (recorte em 4K fica nítido), câmeras separadas por cor, legenda com texto fixo e tempo pela transcrição do áudio montado
---
# Corte de podcast em 4K com reação do plano aberto

- **Episódio em 4K:** baixar o 1080p inteiro para analisar e só os trechos em 4K (`yt-dlp -f 313 --download-sections "*a-b"`, SEM forçar quadro-chave: com força levou 7 min por 88 s; sem, segundos). O trecho começa no quadro-chave anterior: achar o início comparando miniaturas com o 1080p (`offs.py`).
- **Reações:** separar as câmeras por cor (`cam2.py`), folha de quadros só com o recorte do apresentador no plano aberto, escolher boca fechada e emoção que combina. Recorte 1300x1156 em 4K fica nítido; `gamma 1.18` clareia.
- **Montagem:** `montar.py` + `plano.json` (trechos de áudio, modo, reação, legenda escrita à mão). Cada corte ~1 min 40 s de máquina. Cópia em `entregas/clientes/eduardo-schroeder/podcast/2026-11-30-como-voce-fez-isso-130/_CLAUDE/`.
- **Tempo de palavra do DTW é o FIM da palavra**, não o começo: cortar pela onda/silêncio e transcrever cada trecho curto para ver se comeu palavra. Legenda entra no fim da palavra anterior.
- **Troca de câmera na emenda pisca 2 quadros:** conferir com detecção de cena e deslocar só o vídeo (`dv`).
- Headline a y≥1330 e recorte do apresentador mais alto para não cobrir a boca; legenda com largura máxima de 740 px passa no portão.
- Ver [[Podcast com tela dividida de reacao]], [[Ferramenta podcast-reacao tela dividida]], [[Cortes de podcast sempre no Edits]].

- 30/11/2026 (corte 3, testemunho inteiro, 59 s): quando o CEO pede "mais contexto, com início e fim", contar a história toda em ordem e abrir com a frase mais forte dela, que volta no lugar certo. Trecho em que a câmera do episódio mostra só o apresentador vira um corte cheio de ~1 s nele ouvindo. Compressor leve antes do −14 LUFS evita o fim bem mais alto que o resto. O portão reprova texto do microfone ("SHURE") fora da zona segura: mudar um pouco o enquadramento daquele trecho.
