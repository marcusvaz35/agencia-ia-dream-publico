---
tipo: decisao
projetos: [Agencia IA Dream]
tags: [contador, mei, nota-fiscal, nfs-e, financeiro, agentes]
criado: 2026-12-02
atualizado: 2026-12-02
resumo: O agente contador cuida do MEI do CEO (emite a NFS-e no Emissor Nacional com OK e login do CEO, controla notas, limite, DAS e relatório mensal); dados só no HD, fora do GitHub e do cofre
---
# Contador cuida do MEI com OK e login do CEO

- **Pedido (02/12/2026):** "quero criar um agente Contador, pra ele emitir notas pra mim, fazer o controle do meu MEI, tudo que um contador faz". O `contador` já existia (Hélio, preço e margem). Foi ampliado em vez de criar outro, e o original ficou em `.claude/agentes-arquivados/`.
- **Emissão da NFS-e (Emissor Nacional, gov.br/nfse):**
  1. O agente monta o rascunho e mostra a nota inteira.
  2. O CEO dá o OK naquela nota. O download do PDF e do XML vai no mesmo OK.
  3. O CEO entra no gov.br sozinho, porque senha e código são só dele.
  4. O agente preenche no Chrome do CEO e confere campo a campo com o rascunho.
  5. O agente emite. Se algo estiver diferente, para e mostra ao CEO.
  - Rodando como subagente, ele só prepara o rascunho, porque não fala com o CEO no meio.
- **Nunca faz:** pagar guia, resolver captcha (PGMEI) ou guardar senha. Também não transmite declaração nem cancela ou manda nota sem o OK naquele item.
- **Controle:** `ferramentas/mei/mei.py` anota e calcula (nota, receita sem nota, limite com avisos de 70/90/100/120%, DAS, relatório mensal, prazos). A receita sem nota também conta no limite.
- **Onde ficam os dados:** `financeiro/mei/` no HD. A pasta `financeiro/` não está na lista de fontes do `sincronizar-github.sh`, então não vai para o repositório privado. CNPJ, CPF de cliente e valores nunca vão para o cofre.
- **Regras:** em `conhecimento/mei-fiscal.md`, pesquisadas em 02/12/2026 em sites de contabilidade.
  - 2026: limite de R$ 81 mil e DAS de R$ 86,05 para serviço.
  - 2027 a confirmar no texto oficial: a LC 238/2026 levaria o limite a R$ 110 mil em 2027 e R$ 140 mil em 2028. A regra da nota para pessoa física diverge entre as Resoluções CGSN 190 e 195.
- Ver [[Agente nao altera as proprias permissoes]] e [[Agencia IA Dream]].
