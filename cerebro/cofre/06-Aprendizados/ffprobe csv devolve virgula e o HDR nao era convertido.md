---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, hdr, ffprobe, edicao, carro]
criado: 2026-11-18
resumo: ffprobe -of csv=p=0 devolve "arib-std-b67," (vírgula) e o carro-0830.py não reconhecia HDR, copiando o HLG sem converter; corrigido com strip(',') e trava de bt709 no rapido.py
---
# ffprobe csv com vírgula quebrou a conversão HDR→SDR
- 18/11/2026, teste do `rapido.py` no carro: o `-sdr.mp4` saiu HEVC 10 bits HLG (arib-std-b67) e o final também, porque `carro-0830.py` lia `color_transfer` com `-of csv=p=0` e recebia `"arib-std-b67,"`; `trc in (...)` falhava e caía no `ffmpeg -c copy`. A trava antiga (bt709) também usava a mesma leitura e não disparou. Só funcionou antes porque o SDR de 16/11 já existia (bt709).
- Correção: `.strip().strip(',')` nos 3 pontos do `carro-0830.py` (backup `carro-0830.py.bak-antes-trc-17-11`) e trava no `rapido.py` (para com erro se o SDR não for bt709). Teste refeito: SDR e final bt709, 30 fps, −14,1 LUFS, portão PASSOU, ~100 s de máquina (novo 30 s + finalizar 65 s).
- Regra: sempre conferir o final com `ffprobe` (`color_transfer=bt709`) e nunca confiar em arquivo de trabalho que já existia. Ver [[Video HDR do iPhone estoura]] e [[Painel ao vivo e modo rapido do editar]].

Projetos: [[Agencia IA Dream]]
