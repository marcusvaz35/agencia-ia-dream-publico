---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [culto, pregacao, whisper, dtw, rastreio-de-rosto, recorte, transmissao]
criado: 2026-11-22
resumo: Armadilhas ao cortar pregação de transmissão do YouTube — tempo de palavra do whisper erra até 1 s (usar DTW), pausa por volume falha com banda ao fundo, rastreador pega rosto do telão, recorte falha em roupa escura
---
# Corte de pregação de transmissão ao vivo: armadilhas (22/11/2026)

- **Tempo das palavras:**
  - o whisper com `-ml 1` deu tempos com erro de até 1 s entre rodadas;
  - `whisper-cli -dtw large.v3.turbo -nfa -ojf` dá o tempo de cada token. Sem o `-nfa` o DTW desliga sozinho ("not supported with flash_attn");
  - conferido contra as pausas medidas pelo `earshot timeline --json` no próprio mp4. O DTW marca ~0–0,18 s depois do começo da palavra.
- **Pausas:**
  - o limiar de volume corta dentro das palavras quando há banda ou pad ao fundo;
  - usar o intervalo entre frases do whisper ou as pausas ("silences") do earshot;
  - depois de montar, transcrever de novo a voz para achar palavra comida nas emendas (achou "vive", "batendo", "padrões").
- **Rastreio de rosto:**
  - o `rastrear_rosto.py` (YuNet) da skill editor-video seguiu o rosto de uma pintura no telão de LED;
  - sempre olhar a folha de quadros da base vertical e corrigir os pontos.
- **Recorte da pessoa:**
  - camisa preta contra fundo escuro deixa buracos no corpo;
  - para o texto atrás, limitar a camada recortada à faixa da cabeça (máscara com degradê) e pôr o texto só no alto.
- **Imagem:** a transmissão em 1920x1014 cortada em 9:16 aumenta ~1,9x. O Topaz ajuda; o ideal é o arquivo da câmera.

- **Legenda que vaza depois de um cartão de tela cheia:** se o fim do grupo é "o próximo evento", um grupo antes de um cartão fica vivo por baixo dele e reaparece quando o cartão sai. Encerrar o grupo no começo do cartão e conferir no HTML: nenhum grupo atravessa o cartão; nenhum fica mais de 1,3 s depois da última palavra.

Projetos: [[Agencia IA Dream]] · Relacionado: [[Edicao de culto em igreja (referencias do CEO)]]
- **29/11/2026 (prévia do corte "fogo"):** a fonte de pincel saiu "NAO" sem til — conferir acentos (ã, õ, ç, é) em toda fonte decorativa antes do render; e o telão de LED atrás do pregador mostra pedaços grandes do slide no 9:16 — desfocar/escurecer o fundo com o recorte da pessoa (a referência tem fundo desfocado de cinema).
- **29/11/2026 (corte 3 "família"):** plano de plateia da live no escuro (ministração) saiu quase preto, só roxo com pontos de luz — parece tela vazia. Medir o brilho médio de cada plano de plateia antes de usar e descartar os escuros. Abertura em 2 tempos ("MEU TRABALHO É SER PASTOR?" → "NÃO." + "é cuidar da minha casa") evita a leitura errada "meu trabalho não é cuidar da casa".
- **29/11/2026:** gravação local de 43 min (1920x1080, 60 fps): transcrição inteira com DTW em ~2 min 50 s (large-v3-turbo q5, `-nfa -dtw large.v3.turbo -ojf`). O áudio do arquivo local não tinha a fase invertida da live de YouTube (medir antes: somar em mono e comparar).
- **01/12/2026 ("Limpe sua atmosfera", live de 2 h 09):**
  - a live do YouTube tem a fase invertida: em mono (`-ac 1`) a voz cai 20 dB e o whisper transcreve vazio. Medir os dois canais e usar `pan=mono|c0=c0`;
  - QR de PIX e logo da live saem com `delogo` (posições fixas em 1920x1080: QR x 2, y 745, 218x332; logo x 1726, y 54, 192x76);
  - músico do fundo entra no recorte e fica nítido atrás da frase gigante: conferir quadro a quadro e limpar com `LIMPA_POLI` (polígono por intervalo) no kit;
  - film burn no último meio segundo apaga a frase final: deixar o fim seco quando a última frase é texto grande;
  - objeto na mão (copo): usar `dx` na câmera para caber rosto e objeto no 9:16.
- **01/12/2026, alarme falso de palavra cortada (vale para podcast):** antes de corrigir, transcrever o MESMO trecho do original; se ele sai igual, é fala baixa e não corte. E achar o trecho certo pela fala de cada pedaço (transcrever run por run), nunca supor pela duração: som continuando depois do corte pode ser a muleta que foi tirada de propósito.
