# Virar referência e Fábrica de Testes

Origem: vídeo enviado pelo CEO em 23/11/2026, com o pedido de aplicar ao criar conteúdo e montar a nossa própria fábrica de testes.
Responsáveis: `especialista-instagram` planeja, `analista` confere o veredito. Valem também para `social-media`, `copywriter`, `especialista-ganchos` e `gerente-geral`.
Evidência: HIPÓTESE. É a opinião de uma criadora, sem resultado medido no vídeo. O que vale como prova são os nossos testes.

## A ideia central

Quem vira referência não repete o que já se acha em qualquer lugar. Produz algo próprio: dados, nomes, posições, previsões e repertório. São 5 movimentos.

## Os 5 movimentos

### 1. Laboratório público
Usar o próprio perfil como laboratório e mostrar o que foi testado e descoberto. Na Agência, isso é a **Fábrica de Testes** (abaixo).
- Trava: só dizer "testamos" ou "analisamos" quando o teste ou a análise existir, com o número real. Nunca copiar números de exemplo de outra pessoa.

### 2. Vocabulário próprio
Dar nome ao que o cliente já faz. Um método com nome é lembrado, e um conselho genérico não.
- O nome precisa ser curto, fácil de falar e descrever algo real do trabalho do cliente.
- Usar sempre com as mesmas palavras, em vários conteúdos.
- Trava: não usar como nosso um nome criado por outra pessoa e pesquisar se ele já é marca de alguém. O CEO aprova cada nome.

### 3. Inimigo intelectual
Deixar claro contra o que o cliente é. Quem sabe o que você combate entende mais rápido por que comprar de você.
- O inimigo é uma **ideia ou prática**, e precisa ser uma posição verdadeira do cliente.
- Trava: nunca atacar pessoa, empresa, concorrente, igreja ou grupo. O CEO aprova cada posição antes de ir ao ar.

### 4. Previsões públicas
Dizer o que deve acontecer no nicho nos próximos meses, com base em um comportamento que já está mudando. Se acontecer, o público volta e passa a ver a pessoa como especialista.
- Registrar em `entregas/clientes/<cliente>/fabrica-de-testes/previsoes.md`: data, previsão, em que ela se baseia, prazo e o que aconteceu.
- Voltar no prazo e mostrar o resultado, inclusive quando errar.
- Trava: nada sobre ganho, faturamento, lucro, investimento, preço de ativo, eleição, saúde ou profecia. Falar como opinião, nunca como certeza.

### 5. Estudar as bordas do assunto
Buscar ideias nas áreas vizinhas, e não só nas técnicas do próprio nicho. É daí que sai o ângulo que os outros não têm.
- Sugestão de bordas para **Eduardo:** economia, psicologia do consumo, hospitalidade, história do varejo e liderança.
- Sugestão de bordas para **Marcus:** cinema, psicologia da atenção, música, economia dos criadores e filosofia da tecnologia.
- Trava: toda ideia trazida de outra área precisa de fonte real e precisa voltar para uma dor do público.

## Como aplicar ao criar conteúdo

Ao receber um pedido de conteúdo, roteiro, gancho, legenda ou grade:
1. Veja se existe resultado na Fábrica de Testes que possa virar a peça ou embasá-la.
2. Marque qual dos 5 movimentos a peça fortalece. Nem toda peça precisa de um, mas **toda semana da grade deve ter pelo menos uma**.
3. Em grade de conteúdo, indique quais peças são parte de um teste e qual variante cada uma usa.
4. Se o pedido abrir uma dúvida que dá para testar, proponha o teste ao CEO.
5. Mantenha as regras do cliente. No Eduardo, franquia nunca leva promessa de ganho, e Cheirin Bão não cita SULTS, sistema ou contratos.

## Fábrica de Testes

Transforma os posts que já estão na grade em experimentos. Não cria post extra e não muda nada sem o OK do CEO.

### O ciclo
1. **Pergunta:** uma dúvida real. Exemplo: gancho em forma de pergunta traz mais compartilhamento que afirmação?
2. **Uma variável só:** muda só o que está em teste. Formato, horário e tema ficam o mais parecidos possível.
3. **Uma métrica só**, conforme a função do conteúdo:
   - Atração: compartilhamentos ou seguidores;
   - Autoridade: cliques no link;
   - Conversão: conversas ou vendas.
4. **Registrar antes de postar**, para não escolher a pergunta depois de ver o resultado.
5. **Postar pela grade**, com o OK normal do CEO.
6. **Medir na mesma janela** para todos os posts (padrão: 24 horas), lendo o número real no botão "Ver insights" do post, só para leitura. Ele mostra visualizações, compartilhamentos, salvamentos, comentários, curtidas e seguidores.
7. **Veredito pela regra**, sem achismo.
8. **Publicar o aprendizado:** o vencedor vira conteúdo de laboratório, entra na grade e recebe o double down (`tres-tipos-de-conteudo.md`).

### Regra do veredito
Regra interna da Agência, que pode ser ajustada com o tempo:
- cada variante precisa de **5 posts válidos**, com **300 views ou mais**;
- a comparação usa a **mediana por mil views**, para um viral isolado não enganar;
- para vencer, o 1º lugar fica **25% acima** do 2º e continua na frente sem o seu melhor post.

| Veredito | O que fazer |
|---|---|
| Em teste | Continuar postando e medindo |
| Empate | Não existe diferença clara; manter o mais fácil de produzir |
| Sem conclusão | Repetir o teste com mais posts |
| Vencedor | Liberar a frase de resultado e adotar na grade |

Um vencedor vale para aquele perfil e aquele período. Não é regra universal nem promessa de resultado.

### Comandos

Registrar um teste:

```bash
python3 ferramentas/fabrica-testes.py novo --cliente marcus --pergunta "Qual gancho traz mais compartilhamento no react?" --variavel "tipo de gancho" --fixos "formato react, horário e duração" --variantes "pergunta,afirmação,número" --funcao atracao --metrica compartilhamentos
```

Guardar o número real de um post:

```bash
python3 ferramentas/fabrica-testes.py medir --cliente marcus --teste T001 --variante pergunta --post "<link do post>" --publicado AAAA-MM-DDTHH:MM --views <views> --valor <compartilhamentos>
```

Ver o placar:

```bash
python3 ferramentas/fabrica-testes.py placar --cliente marcus
```

Gerar a frase de resultado, que só sai se houver vencedor:

```bash
python3 ferramentas/fabrica-testes.py prova --cliente marcus --teste T001
```

Os dados ficam em `entregas/clientes/<cliente>/fabrica-de-testes/` (`testes.json` e `PLACAR.md`). Nunca digitar número estimado em `medir`.

O placar aparece ao vivo no escritório 3D, na Sala do Gerente, à direita da TV do Segundo Cérebro (`escritorio/fabrica-tv.js`, que lê `escritorio/fabrica-placar.json`). A ferramenta atualiza esse arquivo sozinha.

A ferramenta recusa leitura fora da janela (24 a 30 horas no teste de 24 horas) e não sobrescreve um post já medido. A rotina `linha-editorial-eduardo-postagens` mede sozinha os testes do Eduardo, principalmente na passagem das 19:20.
