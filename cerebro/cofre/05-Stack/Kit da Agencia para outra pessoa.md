---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, github, kit, instalacao]
criado: 2026-11-15
atualizado: 2026-11-15
resumo: Como a Agência + cérebro são empacotados para outra pessoa — pasta ~/Projetos/agencia-ia-dream-kit, marcador de caminho, instalador idempotente, o que fica de fora
---
# Kit da Agência para outra pessoa

- Pedido do CEO (15/11/2026): passar os agentes + o cérebro a outra pessoa via GitHub, "só jogar no Claude e funcionar", com manual passo a passo. Decisões: repositório PRIVADO; só método (sem dados do cliente); do cérebro só o conhecimento (sem diário, preferências pessoais, outros projetos).
- Kit em `~/Projetos/agencia-ia-dream-kit` (30 MB): COMECE-AQUI.md, MANUAL.md, INSTALAR.md, instalar.sh, agentes/comandos/ganchos, conhecimento, ferramentas, escritório 3D (só CC0), `clientes/_modelo`, `cerebro/` (sistema + cofre filtrado), `global/`.
- Caminho da Agência vira o marcador `__PASTA_AGENCIA__`; o instalador troca pelo caminho real. Mescla ganchos em `~/.claude/settings.json` com backup e sem duplicar (bug de duplicação corrigido em 15/11). Testar sempre em HOME falso: `HOME=<tmp> bash instalar.sh --sim --sem-brew`.
- NÃO vai: chaves e logins (cada pessoa usa as próprias — ElevenLabs, MCP do Edits, Instagram, WhatsApp), dados do cliente, vídeos/áudios/música, skills de terceiros ou pagas (EDIT IA PRO, hyperframes, media-use, replica-*), modelos 3D gerados de imagens do CEO, MiroFish (1,4 GB, só instruções).
- Regra: nunca subir para o GitHub sem revisão do `dev-seguranca` e sem OK do CEO.

Projetos: [[Agencia IA Dream]]
- Lições da revisão (15/11/2026): validar o cabeçalho Host em servidor local que dispara `claude --permission-mode auto` (DNS rebinding); listener em rede (Tailscale) só opt-in; baixar modelos com commit e SHA-256 fixos; incluir texto das licenças de fontes/modelos; imagens de referência de terceiros podem ter WhatsApp/endereço/rostos — filtrar antes de publicar; sempre amend + gc depois de corrigir commit local antes do push.
- EDIT IA PRO fica fora do kit compartilhado (licença proprietária); o CEO tem repositório privado separado para uso pessoal em outro computador.
- Reformulação (15/11/2026): dois repositórios privados — kit compartilhável + camada do dono (EDIT IA PRO + preferências do CEO generalizadas); um só instalador, que oferece a camada do dono apenas a quem o `gh` logado enxerga o repositório. Novo computador do dono: logar na MESMA conta Claude (conectores voltam), levar segredos.env por AirDrop, recriar MCP do Edits, extensão Chrome, permissões do Mac.
- Publicado em 15/11/2026: repositórios privados `agencia-ia-dream` (kit) e `agencia-ia-dream-dono` (só o CEO; nunca convidar). Instalar: `gh repo clone <conta>/agencia-ia-dream` e colar o COMECE-AQUI. Testar instalador com `GH_TOKEN=$(gh auth token) HOME=<tmp> bash instalar.sh --sim --sem-brew`. Antes de cada push: `git grep -n "/Users/\|/Volumes"` e revisão do dev-seguranca.
- 404 em repositório privado = esperado sem login/convite (o GitHub esconde que existe). Para o CEO abrir: entrar no github.com com a conta dona; para a outra pessoa: convidar o usuário dela só no repo do kit.
- 15/11/2026: CEO escolheu tornar o repo do kit PÚBLICO (`marcusvaz35/agencia-ia-dream`) para o link abrir sem convite. O repo do dono continua PRIVADO e nunca deve ficar público (EDIT IA PRO). Se um autor de imagem de referência pedir remoção, tirar a imagem e deixar só a descrição. Antes de qualquer novo push no kit público: `git grep` de nomes/caminhos/segredos e revisão do dev-seguranca.
- 24/11/2026: para levar ao outro Mac do próprio CEO, a escolha dele foi usar só o repositório PRIVADO `agencia-ia-dream-dono` com TUDO: agentes, conhecimento, ferramentas, skills, memória, cérebro inteiro e textos de clientes. Ficam fora mídia, segredos e conversas (`.jsonl`). O kit público não foi tocado porque o conhecimento novo tem dados de cliente.
- **24/11/2026, pacote completo do dono** (commit local `10779cc` no clone `~/Projetos/edit-ia-pro-pessoal`, repositório privado `agencia-ia-dream-dono`):
  - 3.447 arquivos, 247 MB, sem arquivo acima de 50 MB;
  - pastas `agencia/`, `claude-global/` e `cerebro/`, mais `instalar-tudo.sh` (idempotente, `--sim`, troca de caminhos, junta ganchos com backup) e `NOVO-COMPUTADOR.md`;
  - para sincronizar depois: `ferramentas/sincronizar-github.sh` (`--sim`, `--commit`, `--varrer`), que só roda nesse repositório.
- **O que ficou de fora:** cerca de 63 GB de mídia, o MiroFish (o `.env` dele tem chave), o `.venv` do editor-video, conversas, logs e as tarefas agendadas ligadas (para não postar em dobro nos dois Macs).
- **Lição:** no Mac, que não diferencia maiúscula de minúscula, a regra `Videos/` do `.gitignore` escondia em silêncio cerca de 880 textos em `entregas/.../videos/`. A regra tem que ser ancorada (`/Videos/`), e o sincronizador agora bloqueia se o `.gitignore` esconder parte do espelho.
- **Varredura de segredos:** trocou por marcador o telefone de um lead e uma chave de telemetria PostHog da skill media-use. Push só depois do APTO do `dev-seguranca`.
- **24/11/2026, push feito:** o `dev-seguranca` deu APTO (zero segredos). O commit `10779cc` está no repositório privado `agencia-ia-dream-dono`. Para instalar no Mac novo: `gh repo clone marcusvaz35/agencia-ia-dream-dono ~/Projetos/agencia-ia-dream-dono` e depois `bash .../instalar-tudo.sh --sim` e `bash .../instalar-tudo.sh` (guia em `NOVO-COMPUTADOR.md`).
- **Pendências da revisão** (`entregas/seguranca/2026-11-24-revisao-pacote-dono.md`):
  - Alto-1: o servidor do escritório está aberto a DNS rebinding. Levar o `HOSTS_OK` do kit para o servidor da Agência;
  - Médio-1: Tailscale sem senha;
  - endurecer a trava do sincronizador e fazê-lo abortar quando faltar uma origem.
- 24/11/2026: o CEO disse que os links do repositório privado "não abrem nada" (404 sem login, como esperado). Alternativa sem login: ZIP do pacote no HD com `git -C <clone> archive --format=zip -o "/Volumes/HD 1TB/Agencia-IA-Dream-pacote-AAAA-MM-DD.zip" HEAD` (209 MB) e o `instalar-tudo.sh` rodado de dentro da pasta descompactada. O ZIP tem dados de clientes: fica só no HD.
