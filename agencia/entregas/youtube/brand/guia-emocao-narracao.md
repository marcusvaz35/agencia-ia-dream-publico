# Guia de emoção na narração (ElevenLabs) — Canal "Histórias que Ninguém Conta"
Coletado em 2026-11-16, páginas oficiais da ElevenLabs lidas só para leitura (nada gerado, nada gasto, nenhuma chave lida). Voz do canal: Lax Whisper (escolha do CEO).

## Fontes (todas elevenlabs.io, lidas em 16/11/2026)
- Modelos: https://elevenlabs.io/docs/overview/models
- Visão geral de texto para voz: https://elevenlabs.io/docs/overview/capabilities/text-to-speech
- Boas práticas / pausas / tags: https://elevenlabs.io/docs/best-practices/prompting/eleven-v3 e .../best-practices (página de prompting)
- Artigo oficial sobre audio tags (existe em português): https://elevenlabs.io/pt/blog/v3-audiotags (só vi o resultado da busca; não abri)
- Modos de estabilidade do v3 (Criativo/Natural/Robusto): resumo de busca da página "Prompting Eleven v3 (alpha)". Não consegui abrir a página de voice settings (erro 403).

## O que cada modelo aceita (FATO = visto na documentação)
| | Multilingual v2 | Eleven v3 | Eleven v4 (novo na lista) |
|---|---|---|---|
| Português do Brasil | FATO: sim (Portugal e Brasil, 29 idiomas) | FATO: sim (`pt`, 70+ idiomas) | NÃO CONFIRMADO (a página diz só "90+ idiomas") |
| Limite por pedido | 10.000 caracteres (~10 min) | 5.000 caracteres (~5 min) | 10.000 caracteres |
| Tags de áudio ([whispers] etc.) | Não. Emoção vem do texto e da pontuação | FATO: sim, a documentação de prompting lista as tags | Não vi tags listadas para o v4 comum |
| Pausas | `<break time="1.0s" />` até 3 s (muitos break = instabilidade); travessão e reticências são menos consistentes | `<break>` NÃO funciona; use reticências, quebra de parágrafo e tags | idem v3 |
| Ponto forte (descrição oficial) | "mais estável em textos longos" | "entrega dramática e performance" | "o mais emotivo" |
| Custo por caractere | NÃO consegui confirmar nas páginas lidas (ver pricing) | idem | idem |

Tags documentadas (FATO): voz — [whispers], [sighs], [exhales], [curious], [excited], [crying], [laughs], [sarcastic]; sons — [swallows], [gulps]. Tags descritivas citadas na própria documentação como exemplo de suspense: [Quiet, reflective narration], [Building tension, measured pace], [Quietly, with controlled fear]. A documentação avisa: tag que a voz não treinou "pode não ficar ótima"; "[whispers]" numa voz que nunca sussurrou funciona, só que com menos confiança. Também avisa que o modelo às vezes FALA a instrução em voz alta (por isso se testa antes). Reticências "..." dão pausa e peso; MAIÚSCULAS dão ênfase; travessão marca corte.
Não existe tag [pause] oficial na lista (só aparecem variações em exemplos). Não vou usar.
Estabilidade no v3 (resumo de fonte secundária de busca da doc): Criativo = mais expressivo e pode "alucinar"; Natural = mais fiel à voz; Robusto = estável, responde menos às tags. Para tags, a doc recomenda Criativo ou Natural.

## Recomendação (HIPÓTESE até o CEO ouvir o teste)
1. **Modelo principal: Eleven v3** (único com PT-BR confirmado + tags + foco em dramaticidade). Gerar em blocos de 600–1.200 caracteres (bem abaixo do limite de 5.000), porque o v3 oscila mais em trechos longos e cada bloco pede um tom.
2. **Plano B: Multilingual v2** (mais estável) usando o MESMO texto sem as tags `[ ]`. Os textos dos `roteiro-narracao.md` foram feitos para isso: as tags ficam entre colchetes, basta apagá-las; o resto (reticências, parágrafos, frases curtas) funciona nos dois.
3. **Eleven v4: só testar se o CEO quiser**; não confirmei PT-BR nem tags.
4. **Risco a testar:** Lax Whisper é uma voz da biblioteca (clone profissional de uma pessoa). NÃO verifiquei se ela rende bem no v3 (vozes clonadas costumam responder menos às tags — NÃO VERIFICADO). O teste de tom responde isso.
5. Lax Whisper é naturalmente rouca e baixa: usar [whispers] só nos clímaxes; senão cansa e vira clichê de terror (risco já anotado em `vozes-candidatas.md`).

## Configurações de voz sugeridas (ESTIMATIVA/HIPÓTESE, ajustar no ouvido)
| Preset | Quando | v3 (estabilidade) | v2 (estab. / similaridade / estilo) | Velocidade |
|---|---|---|---|---|
| A — Calmo/curioso | aberturas, contexto, fechamento | Natural | 50% / 75% / 10% | 0,95–1,0 |
| B — Sombrio/melancólico | sofrimento, perda, luto | Natural | 40% / 75% / 25% | 0,90–0,95 |
| C — Tenso/sussurro | revelação, clímax, medo | Criativo | 35% / 75% / 35% | 0,90–0,95 |
| D — Firme e baixo | desfecho, veredito | Natural | 55% / 75% / 15% | 0,90–0,95 |
Regras: speaker boost ligado; estabilidade MAIS BAIXA = mais emoção (e mais risco de variar); estilo moderado (acima de ~40% costuma soar teatral e é mais lento — NÃO VERIFICADO). Mesma voz e mesma semente de configuração em todos os blocos para não "mudar de pessoa". Não misturar modelos dentro do mesmo vídeo.

## Como escrever o texto falado (regras usadas nos roteiros)
- Frases curtas antes de revelação; frase longa e fluida para contexto.
- Reticências "…" = respiro/suspense; parágrafo novo = pausa maior; travessão = corte seco.
- Tag só quando a cena pede (no máximo 1 a cada 2–3 frases); nunca marcar tom no texto falado fora dos colchetes.
- Números e datas como já escritos no roteiro (por extenso nas passagens do Codex) para a voz ler certo; nomes difíceis conferir no teste (Břevnov, Podlažice, Sedlec, Tre Kronor, Foulpointe, Castellan du Vernet).
- Emoção de documentário de mistério: nada de grito, choro encenado ou sussurro o tempo todo. Sofrimento tratado com respeito e sem sensacionalismo.

## Como medir (custo)
Custo estimado em créditos = número de caracteres (ESTIMATIVA: a doc que li não confirma o custo por caractere de cada modelo; v3 e v2 costumam ser 1 crédito por caractere, Flash metade — NÃO VERIFICADO; conferir no plano da conta antes de gerar). Cada regeneração gasta de novo: reservar ~30–50% a mais para refazer trechos (ESTIMATIVA).
