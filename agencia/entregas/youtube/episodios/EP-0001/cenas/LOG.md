# LOG da geração de imagens — EP-0001 (Tromelin)
Data: 2026-11-16. Ferramenta: Google AI Studio (Playground), modelo **Nano Banana 2.1** (`gemini-nano-banana-2.1`), 16:9, resolução 1K (1376x768), saída só imagem, chrome do Mac (perfil já logado do CEO). Prompts = os de `../storyboard.json` (inglês + bloco de estilo da bíblia visual). Sem HeyGen/ElevenLabs; nada publicado.

## Resultado
- 41 das 58 imagens do storyboard geradas e salvas em `cenas/` (nome `EP0001-cena-NN[a|b|c].png`, 1376x768; subir para 1920x1080 na edição).
- Extras guardados: `EP0001-cena-02a-alt.png` (2ª versão da ilha vista de cima), `EP0001-cena-05b-alt.png` (2ª carta náutica), `EP0001-cena-10b-alt.png` (2ª versão da mão apontando) — geradas por downloads repetidos.
- **PAROU por limite:** o AI Studio mostrou "You've reached your rate limit / reached your quota for the day... upgrade or link an API key". Não cliquei em "Continue to upgrade", não vinculei chave, não resgatei crédito. Faltam as imagens listadas como PENDENTE abaixo; precisa esperar o limite diário zerar (não sei o horário: NÃO VERIFICADO) ou o CEO decidir outra via.
- Custo: nenhum valor foi cobrado na tela. A lista de modelos mostra preço de API para o Nano Banana 2.1 (saída de imagem US$ 0,0336 — unidade não confirmada por mim) e a conta chegou a um limite DIÁRIO, o que sugere uso na cota gratuita, mas NÃO confirmei; não afirmo que é grátis.
- Ritmo: 25–55 s por imagem (mais lento quando o chat acumula histórico; usei um chat novo a cada ~12 imagens).
- Tentativas: 1 por imagem, exceto 02a, 05b e 10b que saíram 2 vezes (as duplicatas viraram "-alt"). 4 imagens foram "perdidas" no download (05b, 10b, 19, 20a: o Chrome salvou com nome errado/atrasado); 05b, 10b e 19 recuperadas; **20a não chegou** e entra na fila de pendentes.

## Problemas de qualidade (para refazer quando a cota voltar)
1. Em várias cenas da ilha (14b, 15a, 15b, 16a, 16b, 17a, 17c) o modelo pôs um NAVIO no horizonte, o que contradiz "esquecidos". Refazer com "empty horizon, no ships anywhere" (regra já acrescentada à bíblia).
2. 11a: ilha com palmeiras (a ilha não tem árvores). Refazer com "flat treeless island".
3. 14a: muito detrito branco que pode lembrar ossos: conferir; 13: rabiscos de texto no mapa (ilegíveis, ok).
Nenhuma imagem teve sangue, corpo, rosto deformado em close ou logo/texto legível. Rostos: só silhuetas/costas/mãos (10b mostra perfil muito escuro e parcial).

## Estado por imagem
| Imagem | Estado |
|---|---|
| cena-01a | GERADA — OK |
| cena-01b | GERADA — OK |
| cena-02a | GERADA — OK |
| cena-02b | GERADA — OK |
| cena-03 | GERADA — OK |
| cena-04a | GERADA — OK |
| cena-04b | GERADA — OK |
| cena-04c | GERADA — OK |
| cena-05a | GERADA — OK |
| cena-05b | GERADA — OK |
| cena-06a | GERADA — OK |
| cena-06b | GERADA — OK |
| cena-07a | GERADA — OK |
| cena-07b | GERADA — OK |
| cena-07c | GERADA — OK |
| cena-08a | GERADA — OK |
| cena-08b | GERADA — OK |
| cena-09a | GERADA — OK |
| cena-09b | GERADA — OK |
| cena-10a | GERADA — OK |
| cena-10b | GERADA — OK |
| cena-11a | GERADA — FRACA: ilha com palmeiras (a ilha real não tem árvores); refazer com "no trees" |
| cena-11b | GERADA — ACEITÁVEL: figuras grandes em primeiro plano, de costas/silhueta; parecem marinheiros |
| cena-12a | GERADA — OK |
| cena-12b | GERADA — OK |
| cena-13 | GERADA — ACEITÁVEL: marcas de escrita no mapa são rabiscos, não legíveis |
| cena-14a | GERADA — ACEITÁVEL: areia com muito detrito/fragmentos que podem parecer ossos; conferir |
| cena-14b | GERADA — FRACA: navio aparece no horizonte (contradiz "esquecidos"); refazer com "no ships" |
| cena-15a | GERADA — FRACA: navio no horizonte; refazer com "no ships" |
| cena-15b | GERADA — FRACA: navio desfocado ao fundo; refazer com "no ships" |
| cena-16a | GERADA — FRACA: navio minúsculo no horizonte; refazer |
| cena-16b | GERADA — FRACA: navio ao fundo; refazer |
| cena-17a | GERADA — FRACA: navio no horizonte; refazer |
| cena-17b | GERADA — OK |
| cena-17c | GERADA — FRACA: navio no horizonte; refazer |
| cena-18a | GERADA — OK |
| cena-18b | GERADA — OK |
| cena-19 | GERADA — OK |
| cena-20a | PENDENTE (cota diária do AI Studio atingida) |
| cena-20b | GERADA — OK |
| cena-21a | GERADA — ACEITÁVEL: bandeira minúscula no navio (histórico); ok |
| cena-21b | GERADA — OK |
| cena-22a | PENDENTE (cota diária do AI Studio atingida) |
| cena-22b | PENDENTE (cota diária do AI Studio atingida) |
| cena-23 | PENDENTE (cota diária do AI Studio atingida) |
| cena-24a | PENDENTE (cota diária do AI Studio atingida) |
| cena-24b | PENDENTE (cota diária do AI Studio atingida) |
| cena-25a | PENDENTE (cota diária do AI Studio atingida) |
| cena-25b | PENDENTE (cota diária do AI Studio atingida) |
| cena-26a | PENDENTE (cota diária do AI Studio atingida) |
| cena-26b | PENDENTE (cota diária do AI Studio atingida) |
| cena-27a | PENDENTE (cota diária do AI Studio atingida) |
| cena-27b | PENDENTE (cota diária do AI Studio atingida) |
| cena-28 | PENDENTE (cota diária do AI Studio atingida) |
| cena-29a | PENDENTE (cota diária do AI Studio atingida) |
| cena-29b | PENDENTE (cota diária do AI Studio atingida) |
| cena-30a | PENDENTE (cota diária do AI Studio atingida) |
| cena-30b | PENDENTE (cota diária do AI Studio atingida) |

## Pendentes (prompts prontos em storyboard.json)
Cenas 20a, 22a, 22b, 23, 24a, 24b, 25a, 25b, 26a, 26b, 27a, 27b, 28, 29a, 29b, 30a, 30b + refazer as "FRACA" acima + thumbnails (3 propostas, nada gerado).

---
# ATUALIZAÇÃO 2026-11-16 (tarde) — Gemini web (conta do CEO, plano Pro)
Ferramenta: app web gemini.google.com no Chrome do Mac (perfil Default, sem Trabalho). Prompt = o do storyboard + prefixo "Create an image in 16:9 landscape aspect ratio:" + bloco de estilo da bíblia. Imagens de 2752x1536 (16:9 exato), baixadas pelo botão "Baixar no tamanho original" e convertidas para PNG com o mesmo tamanho (sem reduzir). Sem anexar imagem de referência (não testado); o estilo ficou coerente mesmo assim. Nenhum limite de uso, cobrança ou pedido de upgrade apareceu. Tentativas: 1 por imagem (29a teve 2).
Obs.: método de salvar via fetch→POST para 127.0.0.1:8798 NÃO funciona no Gemini (as imagens vêm de lh3.googleusercontent.com sem CORS: "TypeError: Failed to fetch"; canvas também falha); o POST para o recebedor em si funciona (respondeu 400 "nao e imagem" ao teste). Por isso usei o botão de download do Gemini, e movi cada arquivo de ~/Downloads para cá logo que chegava. O download só completa se a aba fica aberta ~1 min após o clique; às vezes chegam cópias duplicadas.

## (A) Pendentes geradas — todas 2752x1536 PNG
20a, 22b, 23, 24a, 24b, 25a, 25b, 26a, 26b, 27a, 27b, 28, 29a, 29b, 30a, 30b = OK. 22a = a do AI Studio (1376x768) já salva pelo coordenador.
Ressalvas: 20a tem navio no horizonte (pedido da cena) e vegetação baixa nos cantos; 25a tem um navio distante (aceitável: é o navio que deixa o bote); 29a v1 tem palmeiras ao fundo -> refeita como 29a-v2 (sem árvores); 26b mostra casa com palmeiras (colonial, ok).
## (B) Refeitas (salvas como -v2, antigas mantidas) — 2752x1536
14b-v2, 15a-v2, 15b-v2, 16a-v2, 16b-v2, 17a-v2, 17c-v2 (sem navios: conferido), 11a-v2 (sem palmeiras: conferido), 29a-v2.
## (C) Thumbnails 1280x720 (redimensionadas de 2752x1536, mesma proporção) em ../thumbnails/
A (panela e mar, "15 ANOS"), B (fogueira e horizonte, "PROMETERAM VOLTAR"), C (riscos na pedra, "+ DE 5 MIL DIAS"). Texto renderizado pelo próprio Gemini, legível; sem rostos. Eficácia real só depois de publicar.
## Observação de estilo
Combina com as 41 (pintura digital sombria, azul-petróleo com âmbar), porém as imagens do Gemini vêm com uma moldura/vinheta escura nas bordas, mais forte que as do AI Studio: na montagem, dar crop de ~2–3% (zoom) para tirar a borda.
