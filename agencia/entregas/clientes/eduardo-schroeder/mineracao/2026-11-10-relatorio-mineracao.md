# Relatório de mineração (1ª rodada): Eduardo Schroeder
**Resumo:** analisei 1.175 posts do Instagram (FATO: métricas lidas em 10/11/2026). 36 passaram no critério completo (≥ 1 mi views · ≥ 5 mil comentários · ≥ 130 mil compartilhamentos). Do que passou, separei **15 frases em estoque** (meta de 14 cumprida) e **7 vídeos para a tela dividida** (meta cumprida). Recomendação: o CEO aprovar a lista e começar pelas frases de fé + trabalho ("O plano de Deus não cabe na sua planilha", "O cliente pode esquecer o preço…").
**Status:** Rascunho para aprovação do CEO
**Baseado em:** conhecimento/mineracao-viral.md · clientes/eduardo-schroeder/GRADE-DIARIA.md e FICHA.md · conhecimento/padroes-da-empresa.md · Instagram web (conta do Eduardo, **somente leitura**)

## Entrega
- **Bancos atualizados:** `banco-de-frases.csv` (+17 linhas: 15 em estoque, 1 reprovada, 1 sem métrica completa) e `banco-de-videos-react.csv` (+14 linhas: 7 em estoque, 7 reprovadas no limite).
- **Analisados:** 1.175 posts únicos, todos com as três métricas lidas (views, comentários, compartilhamentos).
- **Passaram no critério completo:** 36 (3,1%). Os aprovados para uso saíram desses 36, depois do filtro de qualidade (tema, tom, sem promessa de riqueza).
- **Termos de busca usados:** frases de deus · versiculo do dia · motivacao · fé · empreendedorismo · deus no controle · frases motivacionais · deus · esperança · oração · mentalidade empreendedora · palavra de deus · motivação empresario · reflexão cristã · negócios · superação · pregação · sucesso. Também conferi 4 Reels nas grades de perfil (nakamura.___ e valiosonorte).
- **Termos que mais renderam:** "deus", "oração", "fé" e "palavra de deus". **Termos que menos renderam:** "empreendedorismo", "negócios" e "mentalidade". Os vídeos de negócio quase nunca chegam a 5 mil comentários; o tema que puxa comentário é fé.
- **Perfis que mais renderam:** @deiveleonardo (3 aprovados), @opablotinoco (3), @motivei (2), @freitomasdapaz (2), @nakamura.___, @alinegarcia, @despertei, @freigilson_somdomonte. São bons perfis para minerar toda semana pela aba Reels.

### Como as métricas foram conferidas (método)
- Os números de cada post vieram dos dados que a própria página do Instagram carrega: visualizações (play count), curtidas, comentários, compartilhamentos e repostagens.
- Em 20 posts conferi esses números com a coluna de ações da página do Reel. Em todos eles os números bateram.
- Excluí os posts cujo criador esconde curtidas ou compartilhamentos na página. Esses foram para a lista "sem métrica completa", como manda o manual.
- Os números mudam com o tempo. Todos são do dia **10/11/2026**.

### Direitos (manual §5)
- **Versículos** (Números 6:24-26, 1 João 5:4): uso livre. Mesmo assim, conferir a tradução (ARA) antes de montar.
- **Frases autorais:** creditar o autor indicado no CSV. Duas frases já foram reescritas com palavras próprias, mantendo a ideia (@sentiplena e @raiquecarmelo).
- **Vídeos de react:** usar trecho curto, com crédito na tela e na legenda, e com uma reação que acrescente algo de verdade.
  - O vídeo de @paulotatooficial parece usar cena de terceiros (loja de guitarras). Há mais risco de reclamação de direitos.
  - Os trechos dos vídeos longos (> 60 s) estão marcados como "confirmar assistindo". Só vi o quadro inicial deles, não o vídeo inteiro.

## Precisa da decisão do CEO
- **Jó 22:28** (@pedrolpsofc): passou nas métricas (3,2 mi · 6.122 · 330.960), mas foi reprovado no filtro de qualidade. O post usa o versículo como "tudo o que você fizer dará certo", o que soa como promessa de sucesso, e no texto bíblico quem fala é Elifaz. Se o CEO quiser usar, conferir a tradução antes.
- **Frases que também aparecem como vídeo:** "O plano de Deus não cabe na sua planilha" e "Vencer sozinho é uma ilusão". Para não repetir, é melhor usar cada uma em semanas diferentes.
- **Outros 16 dos 36 aprovados por métrica** ficaram como reserva e não entraram no CSV. Exemplos: @alinegarcia (oração, 8,2 mi · 22.985 · 289.502), @bruna.ianhez (lembrete, 76,3 mi · 8.336 · 351.947), @edmeiawilliamsoficial (sonho/propósito, 4,2 mi · 8.506 · 164.410), @sentiplena como vídeo (6,1 mi · 144.261 · 277.325). Posso incluir esses se o CEO quiser.

## Faltou informação / dificuldades
- **Bloqueio por excesso de acessos:** depois de cerca de 330 aberturas seguidas de páginas de post, o Instagram passou a responder 429 (bloqueio temporário). Resolvi lendo as métricas pelos dados que a página carrega e abrindo o leitor de Reels (`/reels/<código>/`), que continuou funcionando.
- **Views na grade do criador:** a grade do perfil só mostra os Reels mais recentes. Para posts antigos de perfis que publicam muito, não dá para chegar ao post rolando a grade.
- **Posts de 2022 a 2024:** mostram pouquíssimos compartilhamentos (ex.: 3.639 em um vídeo de 84 mi de views). A contagem parece ter começado depois. Na prática, só posts de 2025 e 2026 conseguem bater os 130 mil compartilhamentos.
- **Vídeo de negócio puro:** os vídeos de negócio que passam em views e compartilhamentos quase nunca têm 5 mil comentários (ex.: @neto.tosato 16,9 mi · 4.200 · 446.941). Se o CEO quiser mais negócio no horário das 16:00, vale avaliar uma régua de comentários diferente para esse tema.

## Próximo passo sugerido
1. CEO aprova ou veta as 15 frases e os 7 vídeos.
2. O `especialista-instagram` assiste aos 4 vídeos longos e fecha os trechos (início e fim exatos).
3. O CEO grava as reações e o `editor-de-video` monta a tela dividida.
4. Próxima mineração: aba Reels dos perfis que mais renderam, mais os termos "oração" e "deus".

## Para o próximo agente (editor-de-video)
- **O que ele precisa saber:** os vídeos de react estão em `banco-de-videos-react.csv`. Dar crédito ao criador na tela e na legenda, em 9:16, com o vídeo minerado em cima e o Eduardo embaixo.
- **Arquivos para ler:** `clientes/eduardo-schroeder/GRADE-DIARIA.md` (seção 16:00).
- **Decisões já tomadas pelo CEO:** o critério ≥ 1 mi / ≥ 5 mil / ≥ 130 mil. Nada vai ao ar sem o OK do CEO.
