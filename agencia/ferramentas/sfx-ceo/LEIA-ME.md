# Efeitos sonoros do CEO: catálogo

**Regra do CEO (24/11/2026):** os efeitos sonoros das edições saem da pasta dele, `/Volumes/HD 1TB/efeitos sonoros pro claud/` ("Efeitos sonoros claude"). Ela tem 11 sons soltos e o "PACK 30 EFEITOS SONOROS", com 50 vídeos em que o som é o áudio. A pasta original **só é lida, nunca alterada**.

Aqui ficam o áudio extraído de cada som em `wav/` (48 kHz estéreo) e o `catalogo.json`, com nome, arquivo original, duração, LUFS, pico, **tipo**, **uso** e **maduro**.
- O tipo foi identificado pelo som, com o Earshot.
- Os arquivos do pack não têm nome: `pack-NN` segue a ordem alfabética dos arquivos.

## Os sons mais usados
| Momento | Tipo | Arquivos |
|---|---|---|
| Prova ou revelação de número | boom grave / hit com cauda | `cinematic-boom-sound-effect`, `pack-41`, `pack-34`, `pack-33` (sub), `pack-16`, `pack-49`, `pack-45`, `pack-13` |
| Troca grande de cena | whoosh grave | `pack-18`, `pack-46`, `pack-28`, `pack-22`, `pack-30` |
| Troca rápida, entrada de texto | whoosh rápido / swish | `pack-35`, `pack-43`, `pack-02`, `pack-17`, `swoosh`, `pack-38`, `pack-27` |
| Antes do cartão final ou da revelação | swell reverso (subida) | `pack-12` (o único que sobe de verdade; `pack-48`, `pack-10` e `pack-20` têm pulsos e não servem como subida) |
| Cena de foto ou print | clique de câmera | `click-1`, `click-2` |
| Cena retrô | projetor 35 mm | `vintage-film-projector-35mm-with-sound-e` |

## Regras de uso
- **Som maduro.** Poucos efeitos e graves de cinema, com o ar discreto.
  - Os 16 sons com `"maduro": false` (bipe nextel, catraca, motor, chaves, zumbido, impressora, explosão e trechos de música) só entram se o CEO pedir.
- **Volume.** Efeitos de 10 a 18 dB abaixo da voz, com o vídeo final a -14 LUFS.
- **Onde vale:** reels, anúncios, explicativos, motion, reacts e promos. Culto também leva efeitos.
- **Onde não vale:** palestra, que segue sem efeito sonoro.
- **Novo som na pasta:** extraia para `wav/`, rotule com o Earshot (`rank` com a busca "a cinematic hit with a long tail" e `full=true` devolve o "sounds_most_like" de cada arquivo) e acrescente ao catálogo.

## Atualização pelo exemplo do CEO (24/11/2026)
- **Um som em cada elemento que entra** (balão, cartão, palavra grande), usando os sons `pack-27`, `pack-38` e `pack-44` (swish curto). O efeito tem que ser **audível**: de 5 a 12 dB acima da voz no momento, e não abaixo dela.
- O `beep-nextel` (destaque da palavra-chave grande) e o `riser-1` (abertura de cena de texto) passaram a "maduro": o CEO usou os dois. O bipe entra no máximo 2 vezes por vídeo.
- **Molde**: os níveis do `som.py` foram subidos e ganharam os tipos `destaque` e `abertura`. Antes do ajuste, o `som.py` foi copiado em `conhecimento/antigo/antes-sfx-ceo/som-molde-antes-nivel-ceo.py`.

## Subpasta "so use esses" (CEO, 29/11/2026)
- O CEO criou `/Volumes/HD 1TB/efeitos sonoros pro claud/so use esses/` com 3 itens e mandou usar **só esses** (cortes da pregação "A Arquitetura de um Legado"; reprovou os pack-xx/boom/whoosh): "esses efeitos sonoros não foi o que pedi pra usar, é pra usar os que estão nessa pasta".
  - `Click 1.mp3` (= `wav/click-1.wav`; o mp3 é de 8 kHz e o ffmpeg não lê, use o wav) — entrada de palavra/texto;
  - `Riser 1.mp3` (= `wav/riser-1.wav`) — começo de cena de texto, antes de palavra grande;
  - `YTDown…Light-Leak-Transition-Film-Burn…mp4` (1080x1920, 1,09 s) — efeito VISUAL de film burn com o som dele (baixo: pico −17 dB, subir o ganho) para transições fortes e o final.
- Quando existir essa subpasta, ela manda sobre o resto do catálogo. Na dúvida, perguntar ao CEO.
