---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [padrao, frases, eduardo, instagram, video]
criado: 2026-11-15
atualizado: 2026-11-30
resumo: Cartão das 06:00 do Eduardo = cópia exata do vídeo base do CEO (letra exata montada dos prints, aspas amarelas Impact fixas, @ cinza, 6,2 s, mesmo áudio); minerar só o tipo das frases campeãs
---
# Cartão 06:00 idêntico ao vídeo base

- CEO (15/11/2026): as frases perderam impacto; "não muda o layout, faça exatamente igual — mesma fonte, mesmo posicionamento, mesmas aspas, @schroedereduardo do jeito que está" e "guarde o vídeo base pra sempre usar o mesmo áudio".
- O que tinha mudado (causa provável): fonte (Georgia/serifa diferente), letra maior ("texto maior" de 11/11), 5 s sem música embutida.
- Medido no vídeo base (720x1280, x1,5): Hoefler Text Regular 68 px, passo 73, centralizado; aspas #FFD71D (glifo Impact) 68x62 em posições FIXAS (abertura x=218, fechamento termina em x=872); @ cinza (70,70,70) ~23 px centralizado na altura da aspa de fechamento; bloco centrado a 0,468 H; 6,2 s com o áudio do base.
- Gerador: `ferramentas/frase-0600/gerar.py` (quebras de linha vêm do texto; letra só diminui se a linha passar de 860 px). Padrão completo e referências com métricas: `conhecimento/frases-0600-padrao-exato.md`.
- Como identificar a fonte de um cartão: renderizar a mesma linha em fontes candidatas com a mesma largura e comparar; depois sobrepor (canal vermelho = ref, verde = nosso) e medir bbox.
- Substitui a regra [[Texto maior nas frases 0600 e 1800]] para as 06:00. Sentimento: [[DNA das frases virais do Eduardo]].

- **30/11/2026, correção:** a letra dos originais NÃO é Hoefler Text; em 15/11 só a posição tinha sido conferida. Solução sem baixar fonte: `ferramentas/frase-0600/letra_exata.py` recorta cada letra dos 16 prints do próprio perfil, mede o espaço de cada par e monta frases novas; frase que já existe em print é recortada dele. Comparado com o vídeo base, sai igual. Ao ampliar a máscara da letra, tirar o que pertence à letra vizinha (senão sobra pedaço de "o" no "f").
- Dever de casa: ao dizer "mesma fonte", comparar o DESENHO das letras ampliado lado a lado, não só a posição.

Projetos: [[Agencia IA Dream]]
