---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [trafego-pago, anuncio, video, lote, maquinas-cafe, cheirin-bao]
criado: 2026-12-01
atualizado: 2026-12-01
resumo: Como gerar muitas versões de anúncio (cabeça + corpo + CTA) a partir do bruto, com valor de investimento sempre na tela e 5 formatos visuais, por um motor em Python
---
# Lote de anúncios: cabeça + corpo + CTA

- **Pedido (01/12/2026):** 5 versões de cada um dos 17 criativos das máquinas de café, mudando o começo, com informação na tela, trocando o vídeo e sempre com o valor de investimento (R$ 80 mil). Total: 85.
- **Partir do bruto, não do vídeo pronto.** O pronto tem legenda, trilha e efeito por cima: a emenda fica com pulo de música e a legenda velha atrapalha. O projeto do Premiere (`.prproj`, gzip + XML) diz em que segundo do bruto está cada trecho.
- **O bruto costuma ter cabeças e CTAs não usados.** Ali havia aberturas que já falam o valor ("Com 80 mil, você não abre a cafeteria…") e um filtro ótimo ("o cadastro é só para quem tem esse valor disponível").
- **Cor:** aprender o LUT comparando o bruto com o pronto (SIFT + regressão) e aplicar `lut3d`. Salvar o master sempre em faixa tv, senão um arquivo em faixa pc escurece o outro no concat.
- **Corte pela onda** com peças separadas (N1, H1, BA, C1…) e **ouvir cada pedaço sozinho**: o Whisper do trecho inteiro esconde tropeço e falso começo (caso real: ele se enrola antes de "enquanto aquela máquina"; o CEO percebeu). Usar como limite os cortes que o editor fez no Premiere.
- **5 formatos:** A pílula aprovada, B moldura café, C tela dividida creme, D papel editorial, E busca. Cada versão = outra cabeça + outro formato. O valor fica na tela do primeiro ao último quadro.
- **Tirado das falas:** "rende 0,5% ao mês", "passa de 14 mil por mês", "quanto pode render", "maior rede de cafeterias do Brasil". Aviso fixo na CTA: "Investimento inicial. Não é promessa de ganho."
- **Som:** a mesma trilha que o CEO usou em cada parte, subida e clique de câmera nas trocas, click 1 nos cartões. Licença da trilha a confirmar antes de pagar mídia.
- **Máquina:** 5 renders ao mesmo tempo (x264 com 4 threads) dão uns 25 s por vídeo. Rodar o portão junto derruba tudo: conferir depois.
- Ferramenta: `agencia-maquinas-cb/trabalho/` (`cortar.py`, `master.py`, `motor.py`, `plano.py`, `lote.py`, `entregar.py`). Ver [[Anuncio de franquia em 5 versoes sem promessa de ganho]] e [[Arte de lower third com valor (overlay)]]. Projeto: [[Agencia IA Dream]]
- **Velocidade:** masters e render no disco interno + `h264_videotoolbox` (11 Mb/s). No HD exFAT com x264, 5 processos levaram a carga a 80–110 e o lote a ~1 vídeo por minuto. Baixar bruto do Drive: 6 MB/s (11 GB = 35 min): pedir o HD com os brutos quando houver.
- **Cena trocada no meio do lote (01/12/2026):** o `.br.json` de cada vídeo diz quais usam a cena; mover só esses (com `.ok` e `.qa`) para `descartado` e rodar o lote de novo. Conferir um quadro por formato e comparar a pasta de entrega com o lote por md5.
- **Formato aprovado pelo CEO (01/12/2026):** 5 formatos (pílula, moldura, tela dividida, papel editorial, busca) com valor fixo na tela, gancho puxado do meio quando a cabeça é lenta e B-roll de menos de 1,5 s por cena nas falas que pedem imagem. Como o lote é por peça, dá para listar por peça quais vídeos carregam cada afirmação a confirmar.
- **Levantar afirmação a confirmar:** procurar na fala, no título, na busca simulada e nos textos do anúncio, com sinônimos ("mensalidade" = "taxa mensal"). Em 01/12/2026 a contagem só pela fala deixou 3 vídeos de fora.
- **Renderizar por peça e juntar (01/12/2026, franquia):** `pecas_render.py` usa o mesmo motor com as outras duas partes vazias; `montar.py` junta com `-c:v copy` e mixa o som do vídeo inteiro. 100 vídeos viram 129 segmentos, cerca de um terço dos quadros. Nada na tela do corpo pode depender da cabeça (título próprio por corpo).
- **Baixar bruto do Drive:** três arquivos ao mesmo tempo com `dd` deu de 10 a 20 MB/s; um só, 3 a 4 MB/s; 8 leituras do mesmo arquivo dão tempo esgotado. O cache do Drive ocupa o disco interno: conferir espaço antes. Dá para transcrever pela pasta sincronizada antes de a cópia acabar.
- **Cor S-Log3 dessa gravação:** LUT aprendido nas máquinas com +0,06 de exposição antes (`grade3.cube`) bate com o vídeo pronto do CEO; os LUTs dele ficam em "Criativos Edu Hub/lut para cor".
- **Antes de soltar o lote:** folha de quadros de 1 começo e 1 corpo em cada formato, com fala longa e com lista. Pessoa com pouco espaço acima da cabeça: cartões do topo com até 104 px e terminando acima de y 440.
- **Ordem que economiza tempo (aprendida nas 100 da franquia):** cortar, `encosta.py`, ouvir cada peça, só então master e render; folha de 1 peça por formato; portão nas peças (não nos vídeos); juntar; medir som nos vídeos finais. Fazer o render antes da escuta custou refazer 26 peças (cerca de 45 min).
- **Aprovados pelo CEO em 01/12/2026:** 85 das máquinas e 100 da franquia, no mesmo formato. Ao aprovar, devolver a tabela "afirmação x quantos vídeos x pastas" calculada pelo plano de peças, para ele confirmar antes da mídia paga.
