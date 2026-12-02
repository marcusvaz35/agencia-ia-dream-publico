---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [referencia, posicionamento, conteudo, testes, laboratorio, instagram, metricas]
criado: 2026-11-23
atualizado: 2026-11-23
resumo: 5 movimentos para virar referência (laboratório público, vocabulário próprio, inimigo intelectual, previsões públicas, bordas do assunto) e a Fábrica de Testes da Agência, com veredito por regra e só número real
---
# Virar referência e Fábrica de Testes

- O CEO (23/11/2026) mandou um vídeo e pediu para aplicar ao criar conteúdo e montar a própria fábrica de testes. Evidência do vídeo: HIPÓTESE, sem resultado medido.
- Regras completas: `conhecimento/virar-referencia-fabrica-de-testes.md`. Ferramenta: `ferramentas/fabrica-testes.py` (`novo`, `medir`, `placar`, `prova`). Dados por cliente em `entregas/clientes/<cliente>/fabrica-de-testes/`.

## Os 5 movimentos
1. **Laboratório público:** testar no próprio perfil e mostrar o que descobriu. Só com teste real.
2. **Vocabulário próprio:** dar nome ao método do cliente. Não usar nome criado por outra pessoa.
3. **Inimigo intelectual:** ser contra uma ideia ou prática, nunca contra pessoa, empresa ou grupo.
4. **Previsões públicas:** registrar data e prazo e voltar para mostrar acerto ou erro. Nada sobre ganho, investimento, saúde, política ou profecia.
5. **Bordas do assunto:** trazer ideias de áreas vizinhas, com fonte real.

## Fábrica de Testes
- Ciclo: pergunta, uma variável, uma métrica, registrar antes de postar, postar pela grade, medir na mesma janela, veredito, publicar o aprendizado.
- Veredito (regra interna): 5 posts válidos por variante, 300 views ou mais, mediana por mil views, 1º lugar 25% acima do 2º e sem depender de um único post.
- O comando `prova` só gera a frase "testamos" quando há vencedor. Isso impede citar resultado inventado.
- Usa os posts que já estão na grade; nada vai ao ar sem OK do CEO. Nome próprio, inimigo e previsão também precisam de OK.

## Testes em andamento
- **T001 (Eduardo, registrado em 23/11/2026):** abertura "Já percebeu" contra lista direta nos textos das 18:00, medindo compartilhamentos por mil views em 24 h. Usa 8 posts já agendados (24/11 a 01/12) e faltam 2 textos (04 e 05/12). Plano em `entregas/clientes/eduardo-schroeder/fabrica-de-testes/T001-plano.md`.
- Dica: antes de produzir algo novo, ver se o que já está agendado forma um teste natural. Registrar antes do primeiro post sair.
- Os números reais ficam no botão "Ver insights" de cada post (só leitura).

## Medição e painel (CEO, 23/11/2026)
- A rotina `linha-editorial-eduardo-postagens` mede sozinha, principalmente às 19:20. Só aceita leitura entre 24 e 30 horas e não sobrescreve post já medido. Precisa do primeiro "Run now" do CEO.
- O CEO quis o medidor visível na Agência: painel na Sala do Gerente, à direita da TV do Segundo Cérebro (`escritorio/fabrica-tv.js`). Ele lê `escritorio/fabrica-placar.json`, que a ferramenta atualiza a cada medição, sem precisar reiniciar o servidor.

Ver [[Grade de conteudo em escada para qualquer nicho]], [[Metodo 5-3 para atrair seguidores qualificados]] e [[Agencia IA Dream]].
