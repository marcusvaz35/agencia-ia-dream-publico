---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [edicao, corte, whisper, fala, conferencia]
criado: 2026-12-01
atualizado: 2026-12-01
resumo: O Whisper apaga falso começo e língua enrolada da transcrição; conferir transcrevendo cada pedaço sozinho e usar como limite os cortes que o editor já fez no Premiere
---
# O Whisper esconde tropeço de fala

- 01/12/2026, anúncio das máquinas: a transcrição do corpo inteiro saiu limpa, mas o áudio tinha um falso começo ("enquanto aquela má…") de 2,7 s. Quem percebeu foi o CEO, na amostra.
- Por quê: o Whisper reescreve a frase como deveria ser e some com repetição e hesitação.
- Como aplicar: (1) transcrever CADA pedaço separado, com silêncio nas pontas; (2) desconfiar de pedaço cuja duração não combina com as palavras; (3) se houver projeto do Premiere, usar os cortes dele como limite e nunca pegar o intervalo inteiro; (4) pedaço de menos de 0,2 s no fim costuma ser sílaba solta.
- Ver [[Lote de anuncios cabeca corpo e CTA]], [[Corte de palestra pela onda para nao comer palavra]] e [[Agencia IA Dream]].
- **01/12/2026, franquia (100 anúncios):** o tempo por palavra do Whisper (DTW) marca o FIM da palavra, uns 0,3 s depois do começo. Cortar por ele comeu o começo de "Nenhum" (virou "um deles", sentido contrário) e deixou pedaço da palavra seguinte no fim de várias peças. Correção: `encosta.py` procura o silêncio real entre a palavra anterior e a primeira, e depois da última. Antes de montar lote: auditar na onda o começo e o fim de toda peça, ouvir cada peça sozinha e ouvir de novo janelas que começam antes do corte (foi assim que apareceu "Você que está avaliando… você está avaliando").
- Em gravação com teleprompter, o "volta um pouquinho" marca retomada: usar a tomada depois dele inteira, nunca emendar as duas.
- **01/12/2026 (2ª correção do CEO no mesmo dia):** ouvir a peça inteira com Whisper não pega "erra e corrige". O que pegou: janelas de 3 s com prompt cheio de tropeços ("Hã, é... a, a gente, não, peraí, faz de novo"). Ferramenta em `ferramentas/ouvir-erros-de-fala/`. **Regra: rodar em todo lote e em todo vídeo falado ANTES do render; é obrigatório, não opcional.**
- Se o erro está no começo da frase e não há outra tomada, começar o gancho na frase seguinte (1B virou "Você não tem um negócio, você tem um emprego…").
- **Regra final (01/12/2026, 3ª correção do CEO no dia):** ponto apontado por duração ou repetição de som NÃO se descarta pela transcrição, nem em janela curta: o Whisper escreveu "que eu mais gosto" limpo em cima de "que eu mais go… que eu mais gosto". Quem decide é o espectrograma (`ferramentas/ouvir-erros-de-fala/ve.py`) ou o ouvido do CEO.
