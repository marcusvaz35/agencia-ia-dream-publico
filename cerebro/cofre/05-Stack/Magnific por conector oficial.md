---
tipo: stack
projetos: [Agencia IA Dream]
tags: [magnific, freepik, ia, imagem, video, mcp, conector, creditos]
criado: 2026-11-23
atualizado: 2026-11-30
resumo: Magnific (antigo Freepik) é usado pelo site no Chrome do Mac já logado; o MCP oficial com OAuth só pode ser adicionado pelo CEO; cada geração precisa de custo mostrado e OK
---
# Magnific por conector oficial

- Endereço do conector: `https://mcp.magnific.com`, adicionado como conector personalizado no Claude. O acesso é por login OAuth da conta, sem chave de API.
- A API direta usa chave e, segundo a documentação, é para planos Business e Enterprise. O conector funciona com qualquer conta.
- Ferramentas úteis e gratuitas: `account_balance`, `simulate_cost`, `simulate_spaces` e `simulate_flows`.
- Regra da Agência: antes de gerar, mostrar o custo ao CEO e esperar o OK. Mídia de cliente só vai ao serviço com autorização.
- Situação em 23/11/2026: o CEO pediu tudo automático. O Claude in Chrome é bloqueado nas configurações do Claude, então o conector não foi adicionado e essa trava não deve ser contornada.
- Caminho em uso: site do Magnific no Chrome do Mac, já logado na conta de design da XFranchising (plano Plus). Geradores de imagem e vídeo conferidos, sem gerar nada.
- O gerador de imagem abre com 4 imagens em 2K: reduzir antes de ler o custo. Regras completas em `conhecimento/magnific.md`.
- Docs: https://docs.magnific.com/modelcontextprotocol. Ver [[Agencia IA Dream]].

## Preços lidos na página em 30/11/2026 (plano Plus, 9:16)
- **Seedream 5.5:** com imagem de referência, 35 créditos (1K) e 50 (2K); sem referência, 25 (1K). Os valores têm 40% de desconto, que pode acabar.
- **Nano Banana 2.1 e Qwen Image 3.0 Pro:** sem crédito no modo relax (o botão ∞ ON); o Nano Banana só em 1K, inclusive com referência.
- **Kling 2.5 (foto para vídeo):** sem crédito em 720p no modo relax.
- **Como ler o preço:** ele só aparece ao passar o mouse sobre o botão Generate, com o pedido escrito; a referência muda o preço, então ler **com** ela. O botão ∞ é uma chave (clicar desliga): deixar como estava.
- **Como economizar:** rosto de personagem no modelo em que ele nasceu; mãos, mesa, comida e cenário no modelo grátis.
- **Trazer a imagem para o Mac (30/11/2026, funcionou 12 de 12):** abrir a criação, interceptar `URL.createObjectURL` e o clique do link, clicar no botão PNG e mandar o blob para `ferramentas/receber-midia-bia.py` (127.0.0.1:8799). A seta da direita passa para a próxima criação; o id está no endereço.
- **Trava contra gasto:** antes de clicar em Generate, conferir por código o texto do botão ("58 35" ou "Relax mode"), x1, 9:16 e 1K, e parar se algo mudar. O formato volta para "Auto" quando se adiciona referência numa página nova.
- **Duas cenas do mesmo lugar** (manhã e noite): gerar a segunda com a primeira como referência; só o texto não mantém a mesa.

- **Motion Control (lido em 30/11/2026):** Kling 2.6 cobra 200 créditos por 3,87 s em 720p; o selo "Credit-free" some quando entra o vídeo de movimento. Higgsfield não está na lista de modelos. Detalhes em [[Trocar a personagem de um video real pela Bia com IA]].
- **Mínimo por clipe:** o Motion Control cobra mínimo de 3 s (150 créditos em 720p) mesmo em corte de 1 s; orçar por plano. A conta é compartilhada: em 30/11 caiu de 24,5 para 17,5 mil em pouco mais de 1 h sem uso nosso, então reler o saldo antes de cada lote.
- **Higgsfield = Kling 3.0 Motion Control (01/12/2026):** a ferramenta `motion_control` do Higgsfield usa o Kling 3.0 MC, e o mesmo modelo existe no Magnific. Preço lido no botão para 3 s: 330 em 720p e 450 em 1080p (o 2.6 em 720p custa 150). A conta do Higgsfield está no plano grátis, com 0 crédito. Para ler preço sem gastar: carregar uma imagem e um vídeo de movimento que já estão em Uploads e ler o número no Generate.
- **01/12/2026:** o botão "Create video" dentro da criação já leva a imagem para o gerador; o modelo do gerador de vídeo fica salvo na conta (estava em Kling 3.0 Motion Control por outra sessão): ler o botão sempre. Kling 2.5: 720p grátis, 1080p 325 créditos. Baixar: `fetch(video.currentSrc)` → recebedor local; imagem: interceptar o blob do botão PNG. 8 imagens + 8 clipes em ~9 min, 0 crédito.
- **01/12/2026, consertar cena de IA sem gerar de novo:** texto embaralhado some com máscara dos pixels claros + `cv2.inpaint`; marca encostada na borda ganha folga com extensão da borda (replicar no painel liso, espelhar no desenho) e avanço leve. Exemplo: `agencia-maquinas-cb/trabalho/clinica_fix.py`. Cena de IA: ler TODO texto da imagem antes de animar.
- **Foto nova de personagem a partir da ficha (02/12/2026):**
  - Na criação da ficha, usar "Use image → Use as reference": abre o gerador com a ficha como @img1, já no Nano Banana 2.1, x1, 9:16, 1K e ∞ (o botão diz "Relax mode", 0 crédito).
  - A grade só entrega miniatura de 447x800; o tamanho cheio (768x1376) sai pelo botão PNG da criação, com o gancho no `URL.createObjectURL`.
- **Vídeo de vários clipes pelo Kling 2.5 grátis (02/12/2026):**
  - o gerador guarda o último modelo usado (pode ser o 2.6 Motion Control, pago): trocar para o Kling 2.5 ("Free gens") e escolher 10";
  - mandar vários pedidos em fila: 6 clipes ficaram prontos juntos em ~2,5 min;
  - baixar direto do `<video>` da criação (`fetch` do `currentSrc` para o recebedor) e passar com a seta da direita.
