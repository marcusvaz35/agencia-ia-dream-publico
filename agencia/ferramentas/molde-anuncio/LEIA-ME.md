# Molde de anúncio

O roteirista preenche o `roteiro.json` (formato em `ROTEIRO-FORMATO.md`) e um comando faz o resto, sem decisão criativa no meio.

## Como usar
Um criativo:
```
"/Volumes/HD 1TB/Agencia IA Dream/ferramentas/molde-anuncio/molde.sh" "<pasta do criativo>"
```
Vários criativos, 2 ao mesmo tempo, com a tabela no fim:
```
"/Volumes/HD 1TB/Agencia IA Dream/ferramentas/molde-anuncio/lote.sh" <pasta1> <pasta2> ...
```

Opções do `molde.sh`:
- `--so-som`: refaz só o áudio (efeitos, mix e volume) e troca o som do vídeo pronto, sem render.
- `--rapido`: prévia em `Renders/<nome>_<versao>-previa.mp4` (codificador da Apple), sem pasta editável e sem conferência.
- `--workers N`: workers do HyperFrames. O padrão é 8; o `lote.sh` usa 4 por fila.
- `--sem-editavel` e `--sem-conferencia`: pulam essas etapas.

Rodar de novo é barato: corte, rostos, base e artes ficam em cache e só são refeitos se o roteiro mudar o que eles usam.

## Quanto tempo leva (medido em 24/11/2026, Mac M5)
- **Um criativo sozinho:** 3 min 28 s, do zero e com a transcrição pronta. Medido no criativo 02, com 45 s de vídeo e 17 falas.
  - Etapas: corte 18 s, recorte 7 s, base 10 s, HyperFrames 54 s, texto da gravação 18 s, final 13 s, conferência 85 s.
- **Lote 03 a 10, com 2 ao mesmo tempo:**
  - 22 min 33 s no relógio para 8 vídeos, cerca de 2,8 min por vídeo.
  - Cada vídeo levou de 3,9 a 8,6 min. Os dois dividem a máquina, então cada um demora mais do que sozinho.
- **Refazer:**
  - Rodar de novo só com o texto das cenas mudado: cerca de 2 min.
  - `--so-som`: cerca de 2 min e meio, quase tudo na conferência.

## O que entrega
Na pasta do criativo:
- `Renders/<nome>_<versao>.mp4`: 1080x1920, 30 fps, bt709, -14 LUFS e pico até -1 dBTP.
- `Renders/<nome>_<versao>-leve.mp4`: a versão para o celular.
- `editavel/`: corte limpo, artes em camada transparente, voz e efeitos em WAV, legenda `.srt` e o XML que o Premiere importa com tudo em faixas. Para abrir: no Premiere, Arquivo > Importar, escolha o `.xml`, e a sequência aparece com as faixas e um marcador por cena.
- `_CLAUDE/conferencia.json`, com estes itens:
  - portão;
  - dados pessoais na tela (`conferir_dados`, com os `proibidos_na_tela`);
  - whisper no áudio final comparado com a fala do roteiro, palavras e números;
  - checagem do roteiro antes do render: palavra proibida, nome proibido e número na tela que não foi dito;
  - recortes e ajustes;
  - som;
  - avisos;
  - tempo de cada etapa.
- `_CLAUDE/molde/<versao>/recortes.jpg`: o rosto escolhido e o recorte de cada tomada. Olhe quando a conferência avisar "rosto incerto".

## Como ele decide sozinho
- **Corte:** o corte pela onda da skill `editor-video`, com as marcas `I` e `F` do roteiro. Os respiros que sobram são partidos sozinhos (até 3 voltas).
- **Imagem:** um recorte fixo por tomada, pelo rosto de quem fala (YuNet). Não há pan nem zoom animado.
  - No `auto`, o recorte alterna médio e fechado por pessoa.
  - Se um rosto vizinho ficaria cortado na borda, o recorte desvia dele ou vira plano de grupo.
  - Placa ou logo da gravação fora da zona segura, ou com nome proibido, reenquadra só aquela tomada, para o portão e o `conferir_dados` passarem. A conferência é feita no corte limpo e de novo no vídeo final.
- **Legenda:** até 3 palavras, com o tempo da transcrição do bruto levado para o corte. Os números saem em amarelo.
- **Som:** só os efeitos da pasta do CEO (`ferramentas/sfx-ceo/catalogo.json`), só os "maduros", de 11 a 17 dB abaixo da voz:
  - o grave, a batida e a entrada que o roteiro pedir;
  - o whoosh grave automático na troca de quem fala;
  - o swell reverso que chega no cartão final.
  - O arquivo varia entre os criativos.
- **Fala baixa:** palavra do fim (ou do começo) que o corte pela onda tiraria por estar baixa volta pelo tempo da transcrição, num trecho próprio com ganho de até +12 dB.

## Limites
- **Quem fala:** em plano aberto com várias pessoas, o molde não sabe sozinho quem está falando e pega o maior rosto. Ponha `quem_x` no roteiro, a posição do rosto de cada pessoa no bruto (ver `ROTEIRO-FORMATO.md`). Quando houver dúvida, a conferência avisa.
- **Tempo da legenda:** vem da transcrição do bruto. Não é medido na onda palavra por palavra, então uma ou outra troca pode sair 0,1 a 0,2 s antes ou depois do v01 feito à mão.
- **Áudio:** o molde não ouve o resultado. A checagem é por medida e por transcrição (whisper-cli).
- **XML:** conferido por leitura (estrutura, caminhos e duração de cada arquivo), mas ainda não aberto no Premiere.
- **Proibidos:** HyperFrames sempre sem as chaves Gemini. O molde não roda `video-pronto.mjs`, não posta, não usa Magnific e não usa Topaz.
