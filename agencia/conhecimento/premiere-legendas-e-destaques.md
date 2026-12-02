# Edição no Premiere: destaques de frase e legenda (CEO, 17/11/2026)

Correção do CEO: **editar no Adobe Premiere Pro** (instalado: 2026 e 2027), não só no Edits/FFmpeg.

## Destaques de frase
- Usar os **modelos de gráficos** do Premiere (Graphics Templates / Essential Graphics, arquivos `.mogrt`) para os destaques de frases. Pasta no Mac: `~/Library/Application Support/Adobe/Common/Motion Graphics Templates/` (há "TITULOS VIRAIS 2.0 - PREMIERE", "Captions and Subtitles", "Social Media" etc.).

## Legenda (plugin que o CEO já usa)
- É o painel **"Legendas"** (extensão CEP em `~/Library/Application Support/Adobe/CEP/extensions/legendas`), que **fica aberto no Premiere**. Janela > Extensões > Legendas.
- Ordem do processo, sempre: **1) transcrever** → **2) escolher o efeito** → **3) escolher a fonte: Helvetica Neue (é a legenda padrão)**.
- Não trocar a fonte nem o efeito sem pedido do CEO.

## Como aplicar
- Quem edita (editor-de-video, editor-de-palestras, editor-viral-podcast) monta no Premiere quando o pedido for corte/Reel com legenda e destaques; só usa FFmpeg/Edits para o que o Premiere não cobre ou se o Premiere não responder (avisar o CEO).
- Respeitar as preferências já registradas por tipo de vídeo (palestra = só legenda; sem efeitos sonoros em palestra/podcast).

## Registro 17/11/2026 — corte Interioriza feito SEM o Premiere (decisão do CEO)
- O controle de tela do Premiere foi interrompido 4 vezes ("user interrupt") e, em segundo plano, os menus Arquivo > Salvar/Novo ficam desabilitados. Por decisão do CEO (opção 1), o corte "Interioriza" (`entregas/clientes/eduardo-schroeder/videos/2026-11-17/12h-podcast-interioriza-dividida.mp4`) foi montado e finalizado por ffmpeg + Pillow (gancho em faixas brancas, legenda palavra a palavra em Helvetica Neue Bold), sem o painel Legendas nem .mogrt.
- Para usar o Premiere de verdade: Mac sem mouse/teclado em uso e Premiere em primeiro plano; pré-montar a base com ffmpeg e finalizar gancho/legenda/exportação no Premiere.
