# Frases das 06:00 do Eduardo — PADRÃO EXATO (CEO, 15/11/2026)

Correção do CEO: as frases estavam sem o mesmo impacto de antes. Regras dele: "minere sempre esses tipos de frases que já deram muito bom", "preste atenção no tamanho do texto pra ficar ajustado no reels", "não mude o layout: mesma fonte, mesmo posicionamento, mesmas aspas, incluindo sempre o @schroedereduardo do jeito que está" e "guarde o vídeo base pra sempre usar o mesmo áudio".

## Vídeo base (NÃO trocar)
- `ferramentas/frase-0600/video-base.mp4` (cópia em `conhecimento/referencias-video/frase-0600-video-base.mp4`): cartão "É sobre sermos gratos…" (2,7 mi views), 720x1280, 6,2 s, com a música (In This Shirt) no tempo certo.
- Todo cartão novo usa o ÁUDIO deste vídeo, do começo, e dura 6,2 s. No Instagram não se escolhe outra música.

## Letra exata (30/11/2026) — LEIA ANTES
A letra dos posts originais **não é Hoefler Text** (o gerador antigo só batia na posição). A letra certa é montada dos próprios prints do CEO: `ferramentas/frase-0600/letra_exata.py` recorta cada letra dos 16 prints (`conhecimento/referencias-frases-0600/ref-10..25.webp`), mede os espaços e monta frases novas. Exemplo de uso e de cartão recortado do print: `entregas/clientes/eduardo-schroeder/videos/2026-11-30-06h-mesmas-frases/gerar_lote.py` (rodar com `uv run --with numpy --with pillow --with scipy python`). Conferido contra o vídeo base: letra, posição e aspas iguais. Faltam no alfabeto: G, K, L, W, X, Y, Z maiúsculos, k, w, y, o número 0 e `?`; o H foi montado de dois I. Cartão novo com letra que falta: avisar o gerente. O gerador abaixo (Hoefler) fica só como reserva.

## Gerador (reserva)
```
uv run --directory ~/.claude/skills/editor-video python "/Volumes/HD 1TB/Agencia IA Dream/ferramentas/frase-0600/gerar.py" --arquivo texto.txt --saida 06h-AAAA-MM-DD-tema.mp4 --png previa.png
```
- O texto vai num .txt com **as quebras de linha que você quer ver na tela** (uma linha do arquivo = uma linha do cartão; linha em branco = espaço entre parágrafos). O gerador não quebra sozinho.
- Medidas (conferidas sobrepondo ao vídeo base, diferença ≤ 4 px): fundo preto; **Hoefler Text Regular** branca, 68 px a 1080, centralizada, passo 73 px; aspas amarelas #FFD71D (glifo Impact) 68x62 — abertura fixa à esquerda (x=218) acima do texto, fechamento fixo à direita (borda em x=872) abaixo; `@schroedereduardo` cinza (70,70,70) pequeno e centralizado, na altura da aspa de fechamento; bloco centrado a 0,468 da altura.
- **Tamanho do texto:** fica 68 px. Se a linha mais larga passar de 860 px, a letra diminui só o necessário (como nos posts originais longos, ex.: Colossenses).
- Linhas curtas, uma ideia por linha, como nas referências ("Acredite, mas se mova. / Ore, mas tome posição.").

## O que minerar (a partir de 22/11/2026)
Referências do CEO (prints em `conhecimento/referencias-frases-0600/`), métricas lidas na tela em 15/11/2026:
| Frase (início) | Views | Curtidas | Compart. |
|---|---|---|---|
| É sobre sermos gratos todos os dias… | 2,7 mi | 30,4 mil | 21,1 mil |
| Acredite, mas se mova… | 2 mi | 25,7 mil | 15,7 mil |
| Agradeça sempre pelo que você tem… | 1,9 mi | 26,8 mil | 15,6 mil |
| Assim diz o Senhor: Faça o seu trabalho… (Colossenses 3:23-24) | 1 mi | 33,7 mil | 9.790 |
| O propósito de Deus é muito grande… | 753 mil | 14,6 mil | 7.163 |
| Coloque Deus acima de qualquer coisa… | 488 mil | 13,1 mil | 4.701 |
| Bom dia! Assim diz o Senhor: Não ande ansioso… (Filipenses 4:6-7) | 486 mil | 13,4 mil | 5.242 |
| Assim diz o Senhor: Eu vou te proteger… (Salmos 121:7-8) | 480 mil | 17,7 mil | 5.399 |
| Não canse de pedir a Deus a direção certa… | 421 mil | 10,4 mil | 2.609 |
| Minha maior evolução foi quando Deus decidiu me reiniciar… | 412 mil | 11,5 mil | 3.008 |
| Dúvida destrói fé… Agora leia da direita para esquerda. | 385 mil | 4.824 | 2.170 |
| Jeremias 29:11 — Que os nossos planos se realizem… | 379 mil | 7.003 | 3.174 |
| Deus te diz: No processo haverá espera… (Salmos 37:5) | 336 mil | 10,1 mil | 2.517 |
| Assim diz o Senhor: Não tema os obstáculos… (Filipenses 4:13) | 310 mil | 8.058 | 2.497 |
| E Deus disse: "Eu irei com você…" AMÉM! | 184 mil | 6.661 | 1.158 |
| Assim diz o Senhor: Não desanime… (2 Coríntios 4:16-17) | 140 mil | 6.465 | 1.336 |
De fora (só tipo de frase, não copiar): oração "Ore o Salmos 46" (@adnacristoni) e "Parece loucura, mas quando você acredita que nasceu para ter as melhores coisas…" (@empreendedorinfluencer, 19,6 mil curtidas, 3.381 envios).

**Tipos que funcionam:** (1) "Assim diz o Senhor:" + promessa de Deus na 1ª pessoa + referência bíblica; (2) fé com atitude em paralelismo ("X, mas Y"); (3) gratidão / bondade de Deus o tempo todo; (4) "Coloque Deus acima…" com promessa que fecha bem; (5) "Bom dia!" + versículo; (6) virada/curiosidade ("Agora leia da direita para esquerda").

## Semana 16–22/11/2026
O CEO pediu para usar as próprias frases campeãs nesta semana (recuperar engajamento): 16 Acredite · 17 É sobre sermos gratos · 18 Colossenses · 19 Agradeça sempre · 20 O propósito · 21 Filipenses "Bom dia!" · 22 Coloque Deus acima. Arquivos: `entregas/clientes/eduardo-schroeder/videos/2026-11-15-06h-referencias/`. A partir de 23/11: frases mineradas nesse mesmo tipo.
