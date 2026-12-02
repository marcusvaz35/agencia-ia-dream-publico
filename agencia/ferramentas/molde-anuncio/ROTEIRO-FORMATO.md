# Molde de anúncio: formato do `roteiro.json`

Pedido do CEO em 24/11/2026: acelerar a edição em massa e deixar o vídeo editável.
O molde (`ferramentas/molde-anuncio/molde.py`) lê **um** `roteiro.json` e faz o resto sozinho:
1. corta pela onda;
2. aplica o recorte fixo por tomada;
3. monta as cenas e a legenda;
4. renderiza, mixa e normaliza o som;
5. gera a versão leve, a pasta editável e a conferência.

Quem escreve o roteiro escolhe as falas e as cenas. Quem roda o molde não decide nada criativo.

Identidade e regras: as do `entregas/clientes/eduardo-schroeder/videos/2026-11-24-anuncios-youtube/BRIEFING.md`, que é a mesma identidade dos criativos 1 e 2.

## Onde fica
`<pasta do criativo>/roteiro.json`, por exemplo `.../2026-11-24-anuncios-youtube/03-modelo-pronto-joel-jota/roteiro.json`.

Transcrição com tempo por palavra, que é compartilhada pelo roteirista e pelo molde:
`uv run --directory ~/.claude/skills/editor-video python helpers/transcribe.py '<bruto.mp4>' --edit-dir '<pasta>/_CLAUDE/edit' --prompt 'Cheirin Bão, franqueado, franqueadora, royalty'`.
O resultado fica em `<pasta>/_CLAUDE/edit/transcripts/<nome do bruto>.json`.

## Campos
```json
{
  "id": "03-modelo-pronto-joel-jota",
  "nome_saida": "modelo-pronto-joel-jota",
  "versao": "v01",
  "fps": 30,
  "falas": [
    {"bruto": "bruto/X3RCyBME0F8_660.mp4", "ini": 56.20, "fim": 59.85,
     "texto": "fala exata, igual à transcrição",
     "quem": "eduardo|franqueado|apresentador",
     "marca": "", "recorte": "auto",
     "original": "0:11:56"}
  ],
  "cenas": [
    {"tipo": "gancho", "fala": 0, "linhas": ["LINHA 1 DA CAIXA BRANCA", "LINHA 2"], "sub": "texto *destacado* embaixo"},
    {"tipo": "frase", "fala": 1, "palavra": "produto", "texto": "Produto em *primeiro lugar*"},
    {"tipo": "caixa", "fala": 2, "texto": "Suporte *desde o começo*", "sub": "opcional"},
    {"tipo": "lista", "fala": 3, "titulo": "ANTES DE FECHAR, ELE CONHECEU",
     "itens": [{"texto": "Distribuição", "palavra": "distribuição"}, {"texto": "Fazenda", "palavra": "fazenda"}]},
    {"tipo": "numero", "fala": 9, "palavra": "126", "titulo": "RESULTADO DE UMA LOJA", "num": "R$ 126 mil", "sub": "nos *primeiros 30 dias*", "de": "R$ 50 mil", "meta": false},
    {"tipo": "citacao", "fala": 12, "rotulo": "EDUARDO SCHROEDER · CO-FUNDADOR", "texto": "“Barriga no balcão *atrapalha a sua expansão*”"}
  ],
  "aviso": {"texto": "Resultado de uma loja. Não é promessa de ganho.", "nas_cenas": [0, 4]},
  "sons": [{"tipo": "grave", "fala": 9, "palavra": "126"}],
  "cta": {"frase": "Quer traçar a sua meta?", "marca": "Cheirin Bão", "botao": "Fale com a gente", "dur": 3.0},
  "gancho_info": {"familia": "taxonomia 3 + contraste", "alternativas": ["...", "..."]}
}
```

## Regras dos campos
- **`falas`**: na ordem em que entram no vídeo, o que permite reordenar. Tempos em segundos **do arquivo bruto**, tirados da transcrição por palavra.
  - `texto` é a fala exata, sem palavra inventada.
  - `marca`: `I` fixa o início exato e `F` fixa o fim exato. Sem marca, o molde procura o vale da onda perto do corte.
  - `recorte`: `auto` deixa o molde escolher o recorte fixo pelo rosto de quem fala. Também aceita `fechado`, `medio` ou `aberto`. Nunca há pan nem zoom animado.
  - `original` guarda o tempo no vídeo do YouTube, para conferência.
- **`cenas`**: cada uma começa na `palavra` da `fala` indicada. Se a palavra faltar, começa no início da fala. Vai até a próxima cena ou até a fala que estiver em `"ate_fala"`.
  - `*texto*` sai em amarelo `#FFC22E`.
  - Tipos: `gancho` (caixa branca na divisa e `sub` embaixo), `frase`, `caixa`, `lista` (cada item entra na sua palavra), `numero` (com `de` riscado e o selo "META" se `meta` for true) e `citacao` (com rótulo pequeno em cima).
  - Fala sem cena fica só com a legenda.
- **`aviso`**: o texto de não promessa aparece nas cenas listadas. Toda cena com número de faturamento leva o aviso.
- **`sons`**: poucos e maduros, só da pasta do CEO. Um `grave` na prova. O `ar` nas trocas grandes e o swell do cartão final são automáticos.
- **`cta`**: cartão final com a frase ligada ao gancho, a marca e o botão.
- **Legenda**: automática, com até 3 palavras e a palavra-chave em amarelo. Some quando a mesma frase já está grande na tela.

## Campos a mais (molde 1.0, 24/11/2026)
Todos são opcionais. Um roteiro sem eles continua valendo.
- **Quem fala na imagem (importante em plano aberto com várias pessoas):**
  - `"quem_x": {"eduardo": 505, "franqueado": 1065}` no topo do roteiro: o centro do rosto de cada pessoa, em pixels do bruto (0 a 1920).
  - `"rosto_x": 1065` dentro de uma fala vale só para ela e passa na frente do `quem_x`.
  - Sem dica, o molde pega o maior rosto (no empate, o mais central) e marca `incerto` na conferência. Confira em `_CLAUDE/molde/<versao>/recortes.jpg`.
- **`ate_fala`** é inclusivo: a cena vai até o **fim** da fala N, se a próxima cena não começar antes. No `gancho`, só a caixa branca (`linhas`) vai até lá; o `sub` acaba na próxima cena.
- **`palavra`**: procura a palavra igual na fala (depois a que começa com ela). Se não achar, procura nas 2 falas seguintes e avisa na conferência. Na `lista`, cada item procura depois do item anterior, podendo cair na fala seguinte. Tudo entra 0,1 s antes da palavra.
- **`titulo`** em `frase`, `caixa`, `lista` e `numero`: cenas seguidas com o mesmo título viram um título só na tela.
- **`numero`**: `de` mostra o valor antigo riscado com uma seta; com `de`, a caneta amarela sublinha o número (`"caneta": false` desliga); `"meta": true` põe o selo META.
- **Legenda:** `"legenda": false` (ou `true`) numa cena força tirar (ou manter). Sem isso, ela some na `citacao` e quando o texto da cena repete a fala (4 palavras ou mais).
- **`amarelo`** numa fala: lista de palavras que saem amarelas na legenda (os números já saem).
- **Texto da tela:** `*palavra*` sai amarelo, `\n` quebra a linha e `~` segura duas palavras juntas (`um~só~dia`). Na fala, `R$~80` deixa "R$ 80" junto na legenda.
- **`aviso`** pode ser uma lista: `[{"texto": "...", "nas_cenas": [...]}, ...]`.
- **`sons`** (regra do CEO de 24/11/2026: só os sons da pasta dele, pelo catálogo `ferramentas/sfx-ceo/catalogo.json`, só os "maduros"):
  - tipos `grave` (boom na prova), `batida` (hit com cauda), `ar` (whoosh grave de troca grande) e `entrada` (whoosh rápido de texto);
  - `volume_db` é opcional; `arquivo` escolhe um som do catálogo pelo nome (ex.: `"pack-41"`);
  - sem `arquivo`, o molde varia o som entre os criativos;
  - os efeitos ficam de 11 a 17 dB abaixo da voz;
  - automáticos: o `ar` na troca de quem fala e um swell reverso que chega no cartão final; `"sons_auto": false` desliga os dois.
  - Som com `palavra` que não é achada é pulado, com aviso.
- **`proibidos_na_tela`**: nomes que não podem aparecer escritos. O molde para antes do render se algum estiver no texto do roteiro e procura também no vídeo pronto. `ignorar_na_tela`: palavras que podem aparecer (cidade, marca).
- **`prompt`**: nomes difíceis, só usado se a transcrição ainda não existir.
- **`layout`**: `{"topo": 880, "faixa_topo": 0, "nitidez": true}`. `faixa_topo` (ex.: 85) deixa uma faixa escura em cima, como no criativo 01.
- **`segura_fim`**: segundos parados no fim, quando não há `cta`.
- **`versao`**: o molde nunca sobrescreve um render que ele não fez. Para outra versão, troque a `versao` (ex.: `v02`).

## O que o molde entrega
Na pasta do criativo:
- `Renders/<nome_saida>_<versao>.mp4`: 1080x1920, 30 fps, H.264 (CRF 16), bt709, -14 LUFS e pico até -1 dBTP.
- `Renders/<nome_saida>_<versao>-leve.mp4`.
- `editavel/`, com os arquivos nomeados `<nome_saida>_<versao>...` (várias versões convivem na pasta):
  - `_corte-limpo.mp4`: a imagem com o recorte, sem texto;
  - `_artes.mov`: todas as artes e a legenda em camada transparente (QuickTime Animation, sem perda, com alfa);
  - `_voz.wav` e `_efeitos.wav`: no nível do vídeo final;
  - `.srt`: a legenda;
  - `.xml`: XML do Final Cut 7 (xmeml), que o Premiere importa com V1 corte, V2 artes, A1/A2 voz, A3/A4 efeitos e um marcador por cena.
- `_CLAUDE/conferencia.json`: resultado do portão, do `conferir_dados`, da checagem do whisper (palavras e números), avisos e o tempo de cada etapa.
- `_CLAUDE/molde/<versao>/`: trabalho do molde (cache, `recortes.jpg` com o rosto escolhido em cada tomada, `planos.json`, projeto HyperFrames em `hf/`, folha do portão em `hf/renders/portao.png`).

## Sons (regra do CEO, 24/11/2026)
- Ponha em `sons` um `{"tipo": "entrada", "fala": n, "palavra": "..."}` para **cada** cena que entra: balão, cartão, item de lista ou palavra grande. O CEO quer um som em cada elemento.
- Use `destaque` (bipe) na palavra-chave principal, no máximo 1 ou 2 por vídeo, e `abertura` (chiado curto) no começo de uma cena de texto.
- Os níveis do molde já deixam o efeito audível (~0 a 2 dB do pico da voz).
