# Oráculo: CasaCerta (análise SEM simulação)

Data: 12/11/2026 · Status: **análise sem simulação**. O MiroFish não está instalado nem tem chaves; não rodei nada. Onde aparece "probabilidade", é julgamento do Oráculo (HIPÓTESE), não medida.
Fontes lidas: `clientes/casacerta/FICHA.md` (Ficha), `entregas/clientes/casacerta/2026-11-12-modelo-preco-margem.md` (Modelo), `entregas/clientes/casacerta/2026-11-12-plano-mvp.md` (MVP).

## 1. Pergunta
A CasaCerta (serviços domésticos com profissionais contratadas pela empresa, piloto no condomínio [condomínio do CEO], Barueri) tem chance de dar certo, e o que precisa ser provado antes de gastar tempo e dinheiro?

## 2. Veredito provisório: TESTAR ANTES (não construir ainda)
- A ideia responde a uma dor real descrita na Ficha (confiança, preço que muda, falta sem reposição). Mas o próprio Modelo mostra que ela só fecha a conta se o morador pagar bem mais que o mercado e se a agenda das profissionais encher. Nenhuma das duas coisas foi testada com uma pessoa real.
- Antes de gastar com site (MVP estimado em ~33 dias úteis) dá para testar as 3 hipóteses abaixo em 1 semana, sem dinheiro e sem postar nada.
- Confiança neste veredito: **ALTA (HIPÓTESE)**, porque ele vem das contradições entre os documentos e não de um palpite sobre o mercado.
- Chance de o negócio, do jeito que está escrito hoje (preço de lista R$ 55 a R$ 70/h, CLT, piloto em 1 condomínio), se pagar: **baixa a média, algo como 25% a 45% (HIPÓTESE, julgamento do Oráculo, sem simulação e sem dado de campo; NÃO é estatística nem chance medida)**. Pode subir bastante se os 3 testes derem certo, ou cair para quase zero se o Teste 1 der não.

## 3. O que os documentos dizem (números reais dos arquivos)
| Dado | Valor | Onde |
|---|---|---|
| Custo mensal de uma profissional CLT (salário R$ 2.200, cenário médio) | R$ 4.673 (ESTIMATIVA) | Modelo, seção 1 e 4.2 |
| Horas pagas por mês / horas vendidas | 210 h / 119,2 h (57%) (ESTIMATIVA) | Modelo, seção 4.1 |
| Preço por hora com margem de 30% (baixo / médio / alto) | R$ 35,55 / R$ 68,46 / R$ 137,18 (ESTIMATIVA) | Modelo, seção 1 |
| Diarista autônoma | R$ 20 a R$ 31/h; diária em Barueri R$ 137 a R$ 231 (média R$ 178) | Modelo, seção 2 (fontes fracas, sem dado de Alphaville/Tamboré) |
| Babá | ~R$ 27/h (SP); R$ 35/h diurna ocasional; R$ 45/h noturna | Modelo, seção 2 |
| Cozinheira, passadoria, organização | sem preço utilizável | Modelo, seção 2 |
| Faixa sugerida para testar no piloto | R$ 55 a R$ 70/h de lista (ESTIMATIVA) | Modelo, seção 8 |
| Horas que cada profissional precisa vender só para se pagar | 78,2 h/mês (~50% das horas produtivas) | Modelo, seção 6.1 |
| Equilíbrio da empresa (custos fixos ILUSTRATIVOS de R$ 8.500/mês) | ~414 h/mês, ~3,5 profissionais | Modelo, seção 6.2 |
| Efeito do desconto recorrente | 10% de desconto leva a margem de 30% para 23%; 20% para 15% | Modelo, seção 5 |
| Preço mínimo (margem zero) | R$ 45,69/h | Modelo, seção 5 |
| Prazo até começar o piloto | ~33 dias úteis (6 a 7 semanas), ESTIMATIVA | MVP, seção 5 |

Conta minha, a partir desses números: R$ 68,46 é cerca de 2,2 vezes o topo da diarista (R$ 31) e cerca de 3,4 vezes a base (R$ 20). O próprio Modelo diz "mais que o dobro". Mesmo a faixa de teste (R$ 55 a R$ 70) fica nesse patamar.

**Lacunas na Ficha que enfraquecem qualquer previsão:** orçamento do piloto, regime de contratação, salários, política de cancelamento, tamanho do [condomínio do CEO] (número de moradias não consta nos arquivos), e se a sogra terá contrato formal.

## 4. Pré-mortem: "daqui a 6 meses fracassou; por quê?" (em ordem de gravidade)
1. **O morador não paga o prêmio.** Preço de lista a ~2x ou mais o autônomo, vendido sobre confiança. Se o vizinho já tem uma diarista de confiança por R$ 20 a R$ 31/h, o argumento "reposição e segurança" precisa valer muito. Sem isso não há vendas, e todo o resto é irrelevante.
2. **A agenda não enche, e a conta quebra.** O preço do Modelo depende de vender 57% das horas pagas; cada ponto de ociosidade a mais sobe o preço necessário (de R$ 68,46 com 20% de tempo não vendável para R$ 77,76 com 30%, Modelo seção 5). Um único condomínio no piloto limita a demanda, e o plano recorrente com desconto só ajuda se de fato enche a agenda.
3. **Tensão interna: "reposição se faltar" x "agenda cheia".** A promessa central da Ficha exige ter profissional reserva, mas o modelo exige que ninguém fique parada. O Modelo trata cancelamentos e faltas como percentuais, mas não vi custo explícito de uma profissional de reserva para cobrir faltas. É uma lacuna do plano, não um erro de conta.
4. **O condomínio dificulta ou veta.** A própria Ficha lista como ponto não resolvido falar com o síndico antes de divulgar. Regras de portaria, prestadores autorizados, horários, ou "não queremos empresa de serviço com exclusividade" podem travar o piloto.
5. **Risco jurídico e trabalhista.** Regime (CLT?), vínculo de quem trabalha dentro da casa do cliente, piso e convenção coletiva não verificados, jornada de 42 h com 2 dias de repouso (Modelo, seção 9). A sogra tocando a operação sem contrato definido (Ficha) é um risco a fechar com contador/advogado.
6. **Um incidente de confiança destrói o produto.** O produto é confiança, o piloto é entre vizinhos. Um problema com uma profissional (principalmente babá, crianças) se espalha rápido em condomínio. Só um incidente pode matar o piloto, por isso a ideia de começar sem babá (MVP, seção 1) é prudente.
7. **Dependência de poucas pessoas.** O CEO ainda precisa contratar, a sogra toca o dia a dia (Ficha). Recrutar, treinar e supervisionar bem exige tempo que não está dimensionado.
8. **Os números do Modelo são quase todos ESTIMATIVA.** Salário, tempo não vendável, cancelamentos, rotatividade e custos fixos (R$ 8.500, ILUSTRATIVO) não foram medidos. O ponto de equilíbrio pode mudar muito.
9. **Gastar com site antes de provar demanda.** O MVP é barato em ferramentas (R$ 0 a ~R$ 250/mês, ESTIMATIVA), mas custa semanas de trabalho. Menos grave, porque dá para vender o piloto por WhatsApp.
10. **LGPD e dados de crianças.** Tratado no MVP (seção 3); fica para o advogado revisar antes de ir ao ar.

## 5. As 3 hipóteses mais arriscadas e os testes de 1 semana

Regras dos testes: custo zero; não postar nada em grupo, rede social ou mural; não divulgar o serviço como oferta; nenhuma promessa de preço ou data; nenhum dado pessoal de vizinho registrado no cofre ou em arquivos da Agência (anotar só números e frases sem nome). Quem conversa com os vizinhos e o síndico é o CEO (ou quem ele indicar). Os limites de "passou/não passou" abaixo são critérios propostos por mim para decidir, não dados do mercado: o CEO pode ajustá-los antes do teste.

### Hipótese 1: o morador paga cerca de 2x o preço do mercado por confiança e reposição
- **Por que é a mais arriscada:** sem ela não existe negócio. Hoje é só uma HIPÓTESE (Modelo, seção 8, item 3).
- **Sinal que PROVA:** a maioria dos vizinhos ouvidos, depois de ouvir o pacote completo (profissional contratada, treinada, reposição se faltar, preço fechado) e o preço, diz que contrataria e cita um valor que chega perto da faixa R$ 55 a R$ 70/h, sem você forçar.
- **Sinal que DERRUBA:** vizinhos reagem "já tenho a minha por R$ 20 a R$ 30" e só se interessam se for perto desse valor; ou só pagam mais por babá, não por limpeza.
- **Teste de 1 semana:** 10 a 15 conversas de 10 minutos com vizinhos que o CEO já conhece, no formato "estou pesquisando" e não "estou vendendo". Perguntas: quem faz hoje, quanto paga por hora ou diária, quando foi a última vez que a pessoa faltou e o que aconteceu, o que mais incomoda. Depois mostrar duas ou três faixas de preço (sem dizer qual é a "certa") e ouvir. Critério sugerido: **pelo menos 5 de 10 aceitariam pagar a faixa de teste ou mais para o serviço que contratam hoje**; menos de 3 de 10 derruba o preço atual.
- **Detalhe importante:** perguntar o que fariam se a profissional faltasse hoje. É a dor que a CasaCerta diz resolver; se a maioria diz "já tenho reserva ou resolvo fácil", o valor da reposição é menor do que se imagina.

### Hipótese 2: a agenda enche o suficiente para a profissional contratada se pagar
- **Por que é arriscada:** o Modelo precisa de ~78,2 h vendidas por profissional só para ela se pagar e de ~414 h/mês para a empresa fechar a conta (com custo fixo ilustrativo). Isso é muita demanda para um condomínio só.
- **Sinal que PROVA:** a soma das horas que os vizinhos dizem que contratariam por semana, ao preço testado, cobre pelo menos uma profissional (cerca de 119 h vendidas por mês, Modelo seção 4.1) e se concentra em dias e horários que cabem em blocos de 4 a 8 horas no mesmo condomínio.
- **Sinal que DERRUBA:** a demanda é pouca (poucas horas, muito espalhada, só fim de semana) ou só vem de quem já tem diarista e não trocaria. Aí o piloto só em [condomínio do CEO] não sustenta nem 1 profissional e precisa abrir para Alphaville/Tamboré.
- **Teste de 1 semana:** nas mesmas conversas, anotar horas por semana, dia e horário preferido, e se aceitaria bloco de 4 horas ou mais. No fim, somar as horas e comparar com ~119 h/mês por profissional. Descobrir também (com o síndico) quantas moradias o [condomínio do CEO] tem, porque isso falta nos arquivos e define o teto da demanda. Critério sugerido: **demanda declarada de pelo menos ~120 h/mês de pessoas que dizem "sim" ao preço**. Atenção: o que a pessoa diz na pesquisa costuma ser maior do que o que ela faz depois, então cobrir só o mínimo já é sinal fraco, e o ideal é folga de pelo menos 2x.

### Hipótese 3: o condomínio (síndico/administração) aceita
- **Por que é arriscada:** a Ficha manda falar com o síndico antes de divulgar, e ainda não aconteceu. O produto inclui "controle de acesso" e "condições comerciais para moradores", o que pede cooperação.
- **Sinal que PROVA:** o síndico/administração aceita que profissionais da empresa entrem com lista de autorizados, diz quais regras de prestadores existem (horário, documento, identificação), e não pede exclusividade, taxa ou aprovação de assembleia que atrase meses.
- **Sinal que DERRUBA:** exige aprovação em assembleia, proíbe empresa nova, cobra taxa, tem prestadora homologada exclusiva, ou reage mal a empresa divulgando para moradores.
- **Teste de 1 semana:** 1 conversa de 20 minutos com o síndico (ou administradora), sem material de venda e sem pedir nada além de ouvir. Perguntas: como funciona a entrada de prestadores hoje, se já há empresa homologada, se há regra sobre divulgar serviço a moradores, o que ajudaria. Critério sugerido: **sem veto e sem exigência que custe dinheiro ou meses**. Se houver dúvida, anotar o que ele pediu por escrito, sem assumir compromissos.

### Teste 4, bônus (não é hipótese de mercado, mas bloqueia tudo)
Ligar para o contador e para um advogado trabalhista (ou agendar) com as perguntas já escritas no Modelo, seção 10: regime, CLT x jornada parcial, piso da categoria, vínculo da sogra. Custo de uma primeira consulta pode existir: o CEO decide. Sem isso o preço do Modelo continua sendo estimativa.

## 6. O que tentar fora desses três testes (barato)
- Perguntar a 5 a 10 concorrentes e profissionais da região o preço real (o Modelo, seção 10, pergunta 13, já pede isso): hoje não há preço de Alphaville/Tamboré/Barueri específico nos arquivos.
- Vender o primeiro mês sem site, por WhatsApp, para 3 a 5 famílias que disserem "sim" nos testes, antes de contratar desenvolvedor. O MVP já admite pagamento por Pix/link manual e escala por WhatsApp.
- Começar por serviço de agenda previsível (limpeza em bloco e/ou plano mensal), como o Modelo sugere, e deixar babá para depois da confiança estabelecida.

## 7. Premissas e limites desta análise
- Li apenas os três arquivos; não pesquisei o mercado de novo e não usei dado externo. Os preços de mercado vêm do Modelo (fontes fracas, segundo o próprio Contador).
- Nenhum número novo foi inventado. As faixas e os critérios de "passou/não passou" são julgamento meu e estão marcados como tal.
- Sem simulação, não há "frequência entre rodadas" para mostrar. Quando houver, mostrarei quantas rodadas, quantos agentes e o custo, sempre como cenário plausível e nunca como chance real.

## 8. Perguntas de simulação que valeriam rodar no MiroFish (quando o CEO liberar chaves e custo)
Sempre começar pequeno (menos de 40 rodadas, conforme o README), repetir cada pergunta mais de uma vez, e usar semente sem nome nem dado pessoal. Cada uma só vale depois dos testes reais acima, para comparar o cenário simulado com o que os vizinhos de verdade disseram.
1. **Reação ao preço:** moradores de condomínio de renda alta, com perfis variados (já têm diarista, não têm, têm criança, trabalham fora), recebem a oferta da CasaCerta a R$ 55, R$ 65 e R$ 70/h. Quem contrata, quem recusa e com que argumento? Que faixa de preço muda o comportamento?
2. **Efeito da mensagem:** a mesma oferta com ênfase em "reposição se faltar", em "profissional treinada e contratada" ou em "controle de acesso para o condomínio": qual argumento move mais gente e qual gera desconfiança?
3. **Rede social do condomínio:** como uma notícia boa e uma ruim (um incidente) se espalham em grupo de moradores? Qual o efeito na confiança em 2 semanas? Útil para decidir o plano de contingência e se vale começar por serviço sem crianças.
4. **Reação do síndico e da administração:** como síndicos de perfis diferentes (cauteloso, aberto, pressionado por moradores) reagem ao pedido de acesso de uma nova empresa. Que condições eles colocam?
5. **Concorrência de quem já tem diarista:** como a diarista atual e a vizinha que a indica reagem à entrada da empresa (indicação, preço, "boca a boca" contra). Que contra-argumentos aparecem?
6. **Profissional e a objeção "por conta própria eu ganho mais":** como candidatas com perfis diferentes reagem à proposta CLT (Ficha, objeção). Quem aceita, quem sai, que dúvidas surgem. Útil para ensaiar recrutamento.
Atenção: estas simulações testam narrativas e reações plausíveis. Não substituem as conversas reais, e o resultado nunca deve ser apresentado como previsão de vendas.

## 9. Recomendação final: TESTAR ANTES
1. Esta semana: conversa com o síndico (Teste 3) e 10 a 15 conversas com vizinhos (Testes 1 e 2). Zero custo, nada postado.
2. Só depois: decidir preço e regime com contador/advogado (Teste 4).
3. Se os testes passarem: piloto de 14 dias por WhatsApp com 3 a 5 famílias antes de construir o site.
4. Se o Teste 1 falhar: ajustar o modelo (ex.: focar em plano mensal e babá, ou rever o modelo de contratação) antes de gastar mais.
5. Quando o CEO liberar chaves e custo: rodar as simulações do item 8 em tamanho pequeno.

Próximo teste barato: Teste 3 (conversa com o síndico), porque ele pode derrubar o piloto no [condomínio do CEO] em um dia.
