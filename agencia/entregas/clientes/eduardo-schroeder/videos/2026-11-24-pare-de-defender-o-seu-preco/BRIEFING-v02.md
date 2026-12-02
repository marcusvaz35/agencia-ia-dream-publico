# Briefing v02: "Pare de defender o seu preço", outro tipo de edição

O CEO reprovou a v01 em 24/11/2026: "faça outro tipo de edição, essa não ficou legal, as imagens atrás não têm nada a ver com o que ele fala".

**Lição:** imagem só entra se mostrar EXATAMENTE o que ele está dizendo. Foto de banco de imagens "parecida" com o tema não serve.

## Novo formato: tela dividida que mostra a negociação
É o formato aprovado hoje no vídeo do McDonald's: `entregas/clientes/eduardo-schroeder/videos/2026-11-24-quanto-lucra-dono-mcdonalds/`, com `montagem/montar.py`, `ENTREGA.md` e a nota "Tela dividida que explica a fala com dados". Reaproveite o código e a identidade, sem reinventar.

- **Embaixo:** o Eduardo em recorte fixo da gravação, sem reduzir a resolução, sem pan e sem zoom animado. Legenda na divisa, até 3 palavras.
- **Em cima:** cada frase vira um gráfico desenhado por nós que mostra literalmente o que ele diz. Nada de foto de banco de imagens. Fundo claro de papel, no estilo editorial (`conhecimento/representar-dados-estilo-editorial.md`): caneta vermelha que circula ou risca e palavra-chave em destaque.

## Roteiro de imagens (casar com a fala)
| Fala | Em cima |
|---|---|
| Gancho: "Quando alguém tenta pagar menos do que você cobra, nunca fique defendendo seu preço. Em vez disso, diga o seguinte." | Caixa branca do gancho na divisa ("NUNCA DEFENDA O SEU PREÇO"). Em cima, uma etiqueta de preço com o valor riscado pela caneta |
| "Alguém chega e diz: nossa, está muito caro" / "proposta tão baixa que chega a ser ofensiva" | Balões de conversa estilo mensagem: "Nossa, tá muito caro 😬" e depois uma proposta baixa |
| "Começa a se explicar, listar tudo o que justifica…, falar mais rápido" | Lista de justificativas crescendo depressa, com várias linhas empilhando |
| "Você passou a ser o candidato e a outra pessoa virou o avaliador" | Dois crachás, "CANDIDATO" em você e "AVALIADOR" no outro. Em "inverta esse jogo", os crachás trocam de lugar |
| "São três movimentos" | Lista 1, 2, 3, com cada item entrando na sua vez |
| "Primeiro, repita o valor… A pessoa diz: eu pago 40. Você responde: 40. E para de falar" | Balão "Eu pago 40". Resposta "40." e depois um balão de "digitando…" vazio, ou um cronômetro de silêncio contando |
| "acaba negociando contra si mesma" | Valor descendo sozinho, riscado pela caneta |
| "Segundo… Me ajuda a entender como você chegou a esse valor?" | Balão com a pergunta exata. Em "agora é a outra pessoa que precisa explicar", os papéis invertem com os crachás |
| "Terceiro… nesse valor não somos a escolha certa para você. Mas, se isso mudar, sabe onde me encontrar." | Balão com a frase exata e depois "conversa encerrada" com um ✓ calmo |
| "Sem raiva, sem discursos, sem tentar provar nada" | 3 itens riscados |
| "Quem não está disponível a qualquer custo se torna muito mais valorizado" | Frase grande com a palavra "valorizado" em destaque |
| "O primeiro a começar a defender o próprio preço geralmente perde força… faça questão de que nunca seja você" | Frase final com "nunca seja você" circulado pela caneta |

Os balões são genéricos: sem nome nem foto de pessoa, sem marca de app e sem logo do WhatsApp.

## Regras
- A fala vai inteira e na ordem, sem respiros. É a mesma base de corte da v01, que pode ser reaproveitada.
- **Gancho:** a fala real dele. O molde 1 de psicologia vai na caixa. No `ENTREGA.md`, a família e as 2 alternativas.
- **Efeitos sonoros só da pasta do CEO** (`ferramentas/sfx-ceo/`): swish na entrada dos balões, grave discreto em "São três movimentos" e no fecho. Poucos e maduros.
- **Exportação:** Full HD 1080x1920, 25 fps, CRF 16 a 18, AAC 320k. Sem Topaz. Não gere nada no Magnific.
- **Velocidade:** meta de ~25 min, reaproveitando o `montar.py` do McDonald's e o corte da v01.
- **Conferência:**
  - o portão PASSA no texto nosso; a frase da blusa é da gravação;
  - o `conferir_dados` acha 0;
  - folha de quadros a cada 2 s, olhada;
  - o whisper encontra todas as frases.
- **Entrega:**
  - `Renders/pare-de-defender-o-seu-preco_v02.mp4`, sem apagar a v01;
  - `ENTREGA.md` atualizado;
  - `legenda-instagram.md`, que pode continuar a mesma se servir.
- Não rode `video-pronto.mjs` e não poste nada.
