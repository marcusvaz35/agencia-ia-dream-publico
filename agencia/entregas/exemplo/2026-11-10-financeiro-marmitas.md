> **PROJETO DE EXEMPLO — usado só para testar a equipe**
> (Projeto fictício. Todos os custos, taxas e imposto abaixo são **DADOS FICTÍCIOS DE TESTE** fornecidos pelo CEO, não dados reais.)

# Financeiro: preço, margem, ponto de equilíbrio e CPA máximo — assinatura de marmitas saudáveis congeladas (home office, SP)

**Resumo (5 linhas no máximo):**
1. Preço recomendado: **Kit 10 = R$ 199,90 (R$ 19,99/refeição)** e **Kit 20 = R$ 389,90 (R$ 19,50/refeição, 2 entregas/mês)** — dentro da faixa R$ 17–22 da pesquisa e acima da Liv Up (R$ 16,99–18,49).
2. Margem de contribuição (MC): Kit 10 = R$ 73,71 (36,9%); Kit 20 = R$ 138,42 (35,5%). Abaixo de R$ 19,32/refeição a meta de 35% não fecha.
3. Ponto de equilíbrio (só custos fixos): 129 kits de 10 (1.290 marmitas) **ou** 69 kits de 20 (1.380 marmitas) **ou** 90 kits no mix 50/50 (1.350 marmitas) por mês.
4. CPA máximo sem recompra: R$ 73,71 (Kit 10) / R$ 138,42 (Kit 20). Com retenção ESTIMADA de 65%: teto R$ 209 / R$ 393; **CPA recomendado R$ 70 / R$ 131**.
5. Contando a mídia para repor quem cancela, a base de empate sobe para ~130–135 assinantes ativos. Tudo é ESTIMATIVA sobre dados fictícios; imposto precisa de confirmação com contador oficial (CRC).

**Status:** Rascunho para aprovação do CEO
**Baseado em:** `.claude/agents/contador.md`; `conhecimento/padroes-da-empresa.md`; `conhecimento/referencias-2026.md` (seção Impostos); `entregas/exemplo/2026-11-10-pesquisa-marmitas.md` (bloco "Para o próximo agente (contador)"); dados fictícios de teste do CEO (10/11/2026). `PROJETO.md` não foi usado nem alterado (projeto fictício).

---

## Entrega

### 1. Premissas

| # | Premissa | Valor | Origem |
|---|---|---|---|
| 1 | Ingredientes + embalagem por marmita | R$ 7,20 | DADO FICTÍCIO DE TESTE (CEO) |
| 2 | Mão de obra variável por marmita | R$ 1,80 | DADO FICTÍCIO DE TESTE (CEO) |
| 3 | Entrega por pedido (1 pedido = 1 entrega) | R$ 18,00 | DADO FICTÍCIO DE TESTE (CEO) |
| 4 | Taxa cartão / Pix | 4,0% / 1,0% | DADO FICTÍCIO DE TESTE (CEO) |
| 5 | Mix de pagamento | 70% cartão / 30% Pix → **taxa média 3,10%** | DADO FICTÍCIO DE TESTE (CEO); média = 0,7×4% + 0,3×1% (cálculo) |
| 6 | Imposto sobre faturamento (Simples Nacional) | 6,0% | **PREMISSA FICTÍCIA** — não é a alíquota real; confirmar anexo/faixa com contador oficial |
| 7 | Custos fixos mensais | R$ 9.500 | DADO FICTÍCIO DE TESTE (CEO) |
| 8 | Kit 10 | 1 entrega/mês | Interpretação minha (CEO só definiu 2 entregas para o Kit 20) — **confirmar** |
| 9 | Kit 20 (assinatura) | 2 entregas/mês (2 × R$ 18) | DADO FICTÍCIO DE TESTE (CEO) |
| 10 | Margem de contribuição desejada | ≥ 35% | DADO FICTÍCIO DE TESTE (CEO) |
| 11 | Retenção mensal de assinantes | 50% / 65% / 80% | **ESTIMATIVA** (cenários; nenhum dado medido) |
| 12 | Referência de mercado | Liv Up kit 20 ~R$ 16,99/ref. (R$ 14,99 na 1ª compra); kit 14 ~R$ 18,49; faixa sugerida R$ 17–22 | FATO em 10/11/2026 (pesquisa); faixa = HIPÓTESE do pesquisador |

**Sobre imposto (2026):** pela nossa referência (`conhecimento/referencias-2026.md`, nov/2026), empresas do Simples ficam dispensadas de destacar IBS/CBS em 2026, mas precisam definir como recolher IBS/CBS a partir de 2027 — isso pode mudar a carga do ano que vem. **Não conferi na Receita Federal nesta tarefa** (teste com premissa fictícia). Confirmar alíquota, anexo e a opção de 2027 com o contador oficial (CRC).

### 2. Cálculo passo a passo
Todas as contas foram feitas com script (`python3 -I`) e conferidas uma segunda vez com `node` — resultados batem.

**Custo variável (CV) por kit**
- Kit 10: 10 × (7,20 + 1,80) + 1 × 18,00 = 90,00 + 18,00 = **R$ 108,00**
- Kit 20: 20 × (7,20 + 1,80) + 2 × 18,00 = 180,00 + 36,00 = **R$ 216,00**
- Observação: como o frete é R$ 18 a cada 10 marmitas nos dois kits, o custo por refeição é igual (R$ 10,80).

**Preço mínimo para MC de 35% (markup)**
Preço = CV ÷ (1 − (imposto + taxa + margem)) = CV ÷ (1 − (6,0% + 3,1% + 35%)) = CV ÷ 0,559
- Kit 10: 108,00 ÷ 0,559 = **R$ 193,20** (R$ 19,32/refeição)
- Kit 20: 216,00 ÷ 0,559 = **R$ 386,40** (R$ 19,32/refeição)

**Preço recomendado (arredondado para cima, terminação ,90)**

| | Kit 10 | Kit 20 |
|---|---|---|
| Preço | R$ 199,90 | R$ 389,90 |
| Preço por refeição | R$ 19,99 | R$ 19,50 |
| (−) Imposto 6% | R$ 11,99 | R$ 23,39 |
| (−) Taxa de pagamento 3,1% | R$ 6,20 | R$ 12,09 |
| (−) Custo variável | R$ 108,00 | R$ 216,00 |
| **= Margem de contribuição** | **R$ 73,71** | **R$ 138,42** |
| **MC %** | **36,9%** | **35,5%** |

### 3. Margem — comparação com a concorrência
Se cobrássemos o preço por refeição da concorrência, com os nossos custos fictícios:

| Preço por refeição | MC % (vale para os 2 kits) | Atinge 35%? |
|---|---|---|
| R$ 14,99 (Liv Up kit 20, 1ª compra) | 18,9% | Não |
| R$ 16,99 (Liv Up kit 20) | 27,3% | Não |
| R$ 17,00 (piso da faixa da pesquisa) | 27,4% | Não |
| R$ 18,49 (Liv Up kit 14) | 32,5% | Não |
| **R$ 19,32 (mínimo calculado)** | 35,0% | No limite |
| **R$ 19,50–19,99 (recomendado)** | 35,5–36,9% | Sim |
| R$ 22,00 (teto da faixa) | 41,8% | Sim |

Leitura: com estes custos **não dá para competir em preço com a Liv Up**; ficamos ~R$ 2,50–3,00 por refeição acima do kit 20 dela. O preço precisa ser justificado pela diferenciação apontada na pesquisa (escolha de pratos, porção e tabela nutricional declaradas, frete incluso, foco em home office) — HIPÓTESE de valor a testar.

### 4. Ponto de equilíbrio
Fórmula: kits/mês = Custos fixos ÷ MC unitária (arredondado para cima).

| Cenário de vendas | MC unitária | Kits/mês | Marmitas/mês |
|---|---|---|---|
| Só Kit 10 | R$ 73,71 | 9.500 ÷ 73,71 = 128,9 → **129** | **1.290** |
| Só Kit 20 | R$ 138,42 | 9.500 ÷ 138,42 = 68,6 → **69** | **1.380** |
| Mix 50/50 (ESTIMATIVA de mix) | R$ 106,06 (média) | 89,6 → **90** (45 + 45) | **1.350** |

Como cada assinante compra 1 kit/mês, "kits/mês" = assinantes ativos. **Atenção:** este ponto de equilíbrio não inclui gasto com anúncios — veja a seção 6.

### 5. CPA máximo (quanto pode pagar por novo assinante)
- **Sem recompra** (só a 1ª compra paga o anúncio): CPA máx. = MC de 1 mês.
- **Com recompra (ESTIMATIVA):** meses médios de vida = 1 ÷ (1 − retenção); LTV = MC mensal × meses médios. Também mostro o LTV limitado a 12 meses (mais conservador).
- **CPA recomendado** = LTV de 12 meses ÷ 3 (regra prática de LTV/CAC ≥ 3, para sobrar dinheiro para os custos fixos e lucro). Pagar o "teto" significa empatar: toda a margem vai para o anúncio e nada sobra para os R$ 9.500 fixos.

| Retenção mensal (ESTIMATIVA) | Meses médios | Kit 10: teto (LTV) | Kit 10: CPA recomendado | Kit 20: teto (LTV) | Kit 20: CPA recomendado |
|---|---|---|---|---|---|
| Sem recompra | 1 | R$ 73,71 | — | R$ 138,42 | — |
| 50% | 2,0 | R$ 147,42 | **R$ 49,13** | R$ 276,84 | **R$ 92,26** |
| 65% | 2,86 | R$ 210,60 | **R$ 69,80** | R$ 395,48 | **R$ 131,08** |
| 80% | 5,0 | R$ 368,55 (12 m: R$ 343,22) | **R$ 114,41** | R$ 692,10 (12 m: R$ 644,54) | **R$ 214,85** |

Payback do CPA recomendado: 0,7 mês (50%), 0,95 mês (65%) e 1,55 mês (80%) — ou seja, a 1ª ou 2ª mensalidade devolve o custo do anúncio.

**Regra de segurança para começar (sem dado de retenção):** usar o CPA **sem recompra** como limite operacional — R$ 73 (Kit 10) / R$ 138 (Kit 20) — até medir a retenção real dos primeiros 2–3 meses.

### 6. Três cenários (muda só a retenção; preço, custos e mix 50/50 fixos)
Pergunta: quantos assinantes ativos são necessários para pagar os fixos **e** a mídia para repor quem cancela, gastando o CPA recomendado?
Fórmula: base de empate = Fixos ÷ (MC média − (1 − retenção) × CPA recomendado médio).

| Cenário (ESTIMATIVA) | Retenção | CPA recomendado médio | Novos assinantes/mês para manter 90 ativos | Mídia/mês | Base de empate com mídia |
|---|---|---|---|---|---|
| Pessimista | 50% | R$ 70,69 | 45 | R$ 3.181 | **135 assinantes** |
| Realista | 65% | R$ 100,44 | 31,5 | R$ 3.164 | **134 assinantes** |
| Otimista | 80% | R$ 164,63 | 18 | R$ 2.963 | **130 assinantes** |

Leitura: com 90 assinantes (ponto de equilíbrio "só fixos") a operação **perde ~R$ 2.900–3.100/mês** depois de pagar a mídia de reposição. O alvo real é ~130–135 assinantes ativos. Nenhum cenário é promessa; o otimista não deve ser tratado como provável.

**Sensibilidade (uma premissa por vez, preços recomendados):**

| Mudança | Kit 10: MC (%) · PE | Kit 20: MC (%) · PE |
|---|---|---|
| Base | R$ 73,71 (36,9%) · 129 kits | R$ 138,42 (35,5%) · 69 kits |
| Ingredientes +15% (R$ 8,28) | R$ 62,91 (31,5%) · 152 | R$ 116,82 (30,0%) · 82 |
| Ingredientes −10% (R$ 6,48) | R$ 80,91 (40,5%) · 118 | R$ 152,82 (39,2%) · 63 |
| Frete R$ 25 por entrega | R$ 66,71 (33,4%) · 143 | R$ 124,42 (31,9%) · 77 |
| 100% cartão | R$ 71,91 (36,0%) · 133 | R$ 134,91 (34,6%) · 71 |
| 100% Pix | R$ 77,91 (39,0%) · 122 | R$ 146,61 (37,6%) · 65 |
| Imposto 8% (em vez de 6%) | R$ 69,71 (34,9%) | R$ 130,62 (33,5%) |
| Imposto 10% (em vez de 6%) | R$ 65,71 (32,9%) | R$ 122,82 (31,5%) |

Os pontos mais sensíveis são **custo de ingredientes, frete e alíquota real** — qualquer um deles pode derrubar a MC para menos de 35%.

### 7. Recomendação de preço
- **Kit 10: R$ 199,90** (R$ 19,99/refeição) — MC 36,9%.
- **Kit 20 (assinatura, 2 entregas/mês): R$ 389,90** (R$ 19,50/refeição) — MC 35,5%; dá ao cliente um desconto visível por refeição sobre o Kit 10.
- Por quê: é o menor preço "redondo" que cumpre a meta de 35% nos dois kits, fica dentro da faixa R$ 17–22 da pesquisa e abaixo da linha performance da Liv Up (~R$ 25,99). Fica **acima** dos kits saudáveis da Liv Up — a diferença precisa ser defendida pela oferta, não pelo preço.
- **Não** recomendo desconto de 1ª compra nos moldes da Liv Up (R$ 14,99/ref. → MC 18,9%) sem ver retenção real.
- Ideia a avaliar (HIPÓTESE): Kit 20 com **1 entrega só** economiza R$ 18 → MC subiria para R$ 156,42 (40,1%), ou permitiria baixar para ~R$ 359,90 mantendo 35%; troca conforto (congelador do cliente) por preço.

### 8. Riscos
- Todos os custos são fictícios; com custos reais, refazer as contas.
- Imposto de 6% é premissa fictícia; a alíquota real do Simples depende do anexo e do faturamento dos últimos 12 meses, e 2027 traz a decisão sobre IBS/CBS.
- Retenção é estimativa pura; se ficar abaixo de 50%, o CPA viável cai para perto do valor "sem recompra".
- Perdas (marmita danificada, reposição, desperdício de produção) **não estão** no custo variável — reclamações de entrega/embalagem são comuns no setor (pesquisa). Sugiro reservar 2–3% para isso quando houver dado real.
- Cartão recebido em 30 dias (se não antecipar) atrasa o caixa; antecipação custa taxa extra não incluída aqui.
- Aceitar VR/VA (citado na pesquisa) costuma ter taxa maior que cartão — não incluído.

### Checklist de qualidade
- [x] Toda premissa tem origem declarada (DADO FICTÍCIO DE TESTE / ESTIMATIVA / FATO da pesquisa).
- [x] Fórmulas aparecem junto com os números.
- [x] Cálculos feitos com script (python3 -I) e conferidos com node.
- [x] Impostos e taxas incluídos.
- [x] Ponto de equilíbrio e CPA máximo mostrados.
- [x] Recomendada confirmação fiscal com contador humano.

## Precisa da decisão do CEO
- Aprovar os preços R$ 199,90 (Kit 10) e R$ 389,90 (Kit 20) para teste — **nada vai ao ar sem o OK do CEO**.
- Confirmar se o Kit 10 é 1 entrega/mês (premissa usada).
- Kit 20: manter 2 entregas/mês ou oferecer opção de 1 entrega mais barata?
- Aceitar começar com CPA limite "sem recompra" (R$ 73 / R$ 138) até medir retenção?

## Faltou informação
- Custos reais (este é um teste com dados fictícios).
- Alíquota/anexo reais do Simples e opção de IBS/CBS para 2027 (contador oficial).
- Retenção/churn real (só existirá depois das primeiras assinaturas).
- Taxa de perdas/reposição e prazo de recebimento do cartão.

## Próximo passo sugerido
- **CEO:** validar preços e premissas; confirmar imposto com contador oficial.
- **Copywriter:** oferta que justifique R$ 19,50–19,99/refeição.
- **Gestor de tráfego:** campanha de teste respeitando o CPA limite abaixo (após OK do CEO).
- **Analista:** medir retenção mês a mês para o contador recalcular o CPA.

## Para o próximo agente (gestor de tráfego)
- O que ele precisa saber:
  - **CPA limite inicial (sem recompra): R$ 73 por assinante do Kit 10 e R$ 138 do Kit 20.** Se a campanha não separa os kits, usar R$ 73 como limite seguro.
  - CPA recomendado se a retenção for medida: 50% → R$ 49 / R$ 92; 65% → R$ 70 / R$ 131; 80% → R$ 114 / R$ 215 (Kit 10 / Kit 20). Retenção é ESTIMATIVA até ter dado real.
  - Meta de negócio: ~130–135 assinantes ativos para empatar contando mídia; 90 só cobre os fixos.
  - Priorizar o Kit 20 quando possível: quase o dobro da MC por assinante.
  - Nenhum orçamento ou anúncio sobe sem o OK do CEO.
- Arquivos para ler: este arquivo; `entregas/exemplo/2026-11-10-pesquisa-marmitas.md`; `conhecimento/referencias-2026.md` (Meta/Google).
- Decisões já tomadas pelo CEO: nenhuma (projeto de exemplo; dados fictícios de teste).

## Para o próximo agente (copywriter)
- O que ele precisa saber:
  - Preços propostos (aguardando OK do CEO): Kit 10 R$ 199,90 (R$ 19,99/refeição); Kit 20 R$ 389,90 (R$ 19,50/refeição, 2 entregas no mês, frete incluso no preço).
  - Estamos ~R$ 2,50–3,00/refeição acima dos kits saudáveis da Liv Up: a copy precisa vender valor (escolha de pratos, porção e tabela nutricional declaradas, praticidade no home office), não preço baixo.
  - Comparação possível sem citar concorrente: "menos de R$ 20 por refeição" (verdadeiro nos dois kits) e "Kit 20 sai mais barato por refeição".
  - Não prometer desconto de 1ª compra, frete grátis extra ou economia em R$ sem aprovação; não citar concorrente por nome sem OK do CEO.
- Arquivos para ler: este arquivo; `entregas/exemplo/2026-11-10-pesquisa-marmitas.md`.
- Decisões já tomadas pelo CEO: nenhuma (projeto de exemplo).
