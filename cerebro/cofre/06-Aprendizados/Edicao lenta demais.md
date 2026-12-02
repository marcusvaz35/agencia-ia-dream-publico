---
tipo: aprendizado
projetos: [todos]
tags: [aprendizado, video, processo]
criado: 2026-11-11
atualizado: 2026-11-28
resumo: Editar 1 vídeo de 3 min levou ~1 h com o processo completo; usuário exige rapidez
---
# Edicao lenta demais

- Causas: várias rodadas de ajuste/re-render (5 versões) e arquivos grandes regravados no HD externo.
- Solução: ferramenta de 1 comando, trabalhar no disco interno, renderizar 1 vez, conferir 6 quadros. Ver [[Rapidez para cumprir prazos]].
- 28/11/2026: com dois editores renderizando ao mesmo tempo no disco interno (~8 GB livres), uma render da v03 falhou por falta de espaço. Com o disco apertado, rodar uma render por vez e limpar os temporários de cada edição.

Projetos: [[Agencia IA Dream]]

- Conferir sempre quadros do MEIO do vídeo e medir brilho (ffmpeg signalstats YAVG por 0,5 s): um overlay de flash de corte mal calculado escureceu 10 s de um protótipo e o portão de qualidade não pegou (12/11/2026).

- 28/11/2026 (CN Business Conf, 4 cortes no estilo r07qxo): o CEO reclamou "ta demorando muito". O editor fez 10 amostras e depois parou os 4 renders já prontos para corrigir a cor da pele e recomeçar tudo (cada render leva uns 15 a 20 min). Regra: depois da amostra conferida, nada de nova rodada de cor ou ajuste fino no lote. Entregar cada vídeo assim que ele passar no portão (marcador PRONTO.txt), sem esperar o lote inteiro. Alarme do portão por texto que já está na gravação não justifica um novo render.
