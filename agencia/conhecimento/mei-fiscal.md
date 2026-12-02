# MEI: notas, impostos e prazos (pesquisa de 02/12/2026)

Base do `contador` para cuidar do MEI do CEO. Pesquisa em sites de contabilidade e de notícia em 02/12/2026. **Nenhuma regra foi conferida ainda no texto oficial** (Planalto, Diário Oficial, Receita Federal). Antes de uma decisão que dependa dela, conferir na fonte oficial e anotar aqui a data da conferência.

Os dados do MEI do CEO não ficam aqui. Eles ficam em `financeiro/mei/` (só no HD, fora do espelho do GitHub e fora do cofre).

## O que vale em 2026
| Assunto | Regra | Nível |
|---|---|---|
| Limite de faturamento | R$ 81.000 no ano (R$ 6.750 por mês de atividade no ano em que abriu) | Fontes concordam |
| Passou do limite em até 20% (até R$ 97.200) | Continua MEI até dezembro, paga DAS complementar sobre o excesso e vira ME no ano seguinte | Fontes concordam |
| Passou mais de 20% | Desenquadra com efeito desde janeiro (retroativo) | Fontes concordam |
| O que conta no limite | Toda a receita bruta, com nota ou sem nota | Regra geral do Simples |
| DAS-MEI (mensal, vence dia 20) | 5% do salário mínimo (R$ 1.621 em 2026) + R$ 1 (ICMS, comércio/indústria) e/ou R$ 5 (ISS, serviços): R$ 82,05 comércio/indústria, R$ 86,05 serviços, R$ 87,05 os dois | Fontes concordam; conferir o valor na guia |
| Declaração anual (DASN-SIMEI) | Até 31 de maio, sobre o ano anterior. Atraso: multa mínima de R$ 50 ou 2% ao mês, até 20% | Fontes concordam |
| Nota de serviço (NFS-e) | Para quem presta serviço, desde 01/09/2023 a nota sai pelo **Emissor Nacional** (gov.br/nfse), de graça, na web ou no app | Fontes concordam |
| Nota de produto | Venda de mercadoria usa NF-e (ou NFC-e), não NFS-e | Fontes concordam |
| Nota para empresa (CNPJ) | Obrigatória | Fontes concordam |
| Nota para pessoa física | Dispensada em 2026 (o cliente pode pedir) | Fontes concordam para 2026 |
| Empregados | 1 empregado | Fontes concordam |
| Reforma tributária em 2026 | MEI e Simples não destacam CBS/IBS nas notas em 2026 | Ver `referencias-2026.md` |

## O que muda em 2027 (A CONFIRMAR no texto oficial)
- **LC 238/2026** (sancionada em 21/10/2026, segundo as fontes): limite de R$ 110 mil em 2027 e R$ 140 mil em 2028, até 2 empregados e perdão da parte do INSS do DAS vencida até 13/10/2026 para quem pagar em dia depois. Uma fonte diz que o aumento depende de previsão nas leis de orçamento de 2027 a 2029.
- **Nota para pessoa física em 2027:** a Resolução CGSN 190/2026 teria acabado com a dispensa. Depois, a Resolução CGSN 195/2026 e um decreto de outubro de 2026 teriam mantido a dispensa (com a DASN-SIMEI servindo de documento). As fontes não concordam: conferir antes de janeiro.

## Como emitir a NFS-e (Emissor Nacional)
1. Entrar em gov.br/nfse (Emissor Nacional) com a conta gov.br (ou certificado digital). Quem entra é o CEO: senha e código nunca são digitados pelo agente.
2. Nova NFS-e: data de competência, tomador (pelo CNPJ ou CPF o sistema preenche o resto), município da prestação, código de tributação nacional do serviço, descrição e valor.
3. Conferir a tela final e emitir. Baixar o PDF (DANFSe) e o XML.
4. Cancelar ou substituir só com o OK do CEO, dentro do prazo que o Emissor mostrar.

## Rotina do mês
- Registrar cada nota emitida e cada receita sem nota (`ferramentas/mei/mei.py`).
- Até o dia 20: gerar o **Relatório Mensal das Receitas Brutas** do mês anterior (obrigatório guardar, junto com as notas de compra e de venda; não é enviado ao governo).
- Até o dia 20: DAS pago. O CEO gera a guia no PGMEI (tem captcha) e paga. O agente só lembra e anota.
- Ver o limite do ano: avisar com 70%, 90% e 100%.

## Fontes
- Limite e DAS 2026: [Contabilizei](https://www.contabilizei.com.br/contabilidade-online/faturamento-mei-2026/), [Contmatic](https://simplifique.contmatic.com.br/blogs/mei-2026-limite-faturamento-o-que-muda), [Cora](https://www.cora.com.br/blog/limite-mei-2025/), [Balancinho](https://www.balancinho.com.br/tabela-mei)
- LC 238/2026: [Fenacon](https://fenacon.org.br/noticias/sancionada-lei-que-amplia-limite-de-faturamento-do-mei/), [JS Contadores](https://jscontadores.com.br/lei-complementar-238-2026-amplia-limite-do-mei-para-r-110-mil-em-2027-e-r-140-mil-em-2028/), [Dinastia Contábil](https://www.dinastiacontabil.com.br/lc-238-2026-novo-limite-do-mei-dois-empregados-e-perdao-de-dividas/)
- NFS-e do MEI: [Contabilidade Clara](https://contabilidadeclara.com.br/mei-precisa-emitir-nfse-nacional-novembro-2026-decreto/), [Athena Office](https://blog.athenaoffice.com.br/mei-e-nota-fiscal-nfse-nacional/), [Hopecont](https://hopecont.com/blog/nfse-emissor-nacional-obrigatoria/), [Fisco](https://fisco.com.br/artigos/emissor-nacional-nfse-portal/)
- Nota para pessoa física em 2027: [Winsite](https://winsitegestao.com.br/blogs/central-do-mei-microempreendedor-individual/nota-fiscal-do-mei-em-2027-o-que-muda-e-o-que-nao-muda), [Radar da Reforma](https://radardareformatributaria.com/mei-dispensado-nota-fiscal-pessoa-fisica-2027-decreto/)
- DASN-SIMEI: [Agência Gov](https://agenciagov.ebc.com.br/noticias/202605/microempreendedor-individual-mei-tem-ate-31-de-maio-para-entregar-declaracao-anual), [CRC-SP](https://online.crcsp.org.br/portal/noticias/noticia.asp?c=11014)
