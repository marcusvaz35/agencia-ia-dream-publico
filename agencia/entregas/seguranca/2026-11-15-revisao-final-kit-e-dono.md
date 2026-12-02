# Revisão final de segurança e privacidade: kit compartilhável e camada do dono

Data: 15/11/2026 · Revisor: dev-seguranca · Modo: só leitura (nenhum arquivo dos repositórios, de `~/.claude`, do cofre ou da Agência foi alterado; nenhum instalador foi executado, só `bash -n` para checar a sintaxe).
Revisão anterior: `2026-11-15-revisao-kit-agencia.md` (NÃO APTO até corrigir ALTO-1 e decidir ALTO-2).

## Vereditos

| Repositório | Veredito |
|---|---|
| 1. Kit compartilhável (`/Users/marcusbrito/Projetos/agencia-ia-dream-kit/`, commit f76ca49) | **APTO para publicar (privado) e compartilhar**, sem CRÍTICO nem ALTO. Há 1 MÉDIO para o CEO decidir (imagens de terceiros) e 1 MÉDIO sobre o instalador. Os dois ALTO da revisão anterior estão resolvidos. |
| 2. Camada do dono (`/Users/marcusbrito/Projetos/edit-ia-pro-pessoal/`, commits 73f7242 enviado + 7fd8d2f local) | **APTO para enviar ao GitHub (privado)**, sem CRÍTICO nem ALTO. Antes de confiar no fluxo "instalar em outro Mac" é preciso corrigir 1 MÉDIO: o nome do repositório não bate com o que o instalador procura. |

Nada vai ao ar sem o OK do CEO: este relatório só recomenda. Nenhum push foi feito por mim.

## Achados

### CRÍTICO
Nenhum nos dois repositórios.

### ALTO
Nenhum nos dois repositórios.

### MÉDIO

**[MÉDIO-1] Kit: imagens de referência de terceiros com nomes, rostos, endereços de igrejas e créditos de designers legíveis**
- Onde: `conhecimento/referencias-artes-evento/` (15 imagens) e `conhecimento/referencias-telao/` (19 imagens). Total: 34, e `ref-02` e `telao-11` estão fora.
- Abri 17 das 34 com Read. O que ainda aparece legível (não é dado do CEO nem de cliente, é de terceiros):
  - `ref-05.jpg`: nome do pastor (PR Davi Silva), endereço completo da igreja (Contagem) e, na lateral direita, um crédito vertical minúsculo com o que parece um telefone de designer (parcialmente legível, não consegui confirmar os dígitos).
  - `ref-07.jpg`: nome do pregador ("Past. Derrick"), rua e cidade (Lagos), data.
  - `ref-06.jpg`, `ref-11.jpg`, `ref-16.jpg`: endereços de igrejas (Aparecida, Goiânia, Campinas); `ref-16.jpg` tem ainda o @ de um designer escrito na vertical.
  - `ref-04.jpg`: @ de perfil do autor da arte. `ref-14.jpg`: rosto de aparência de personagem de TV famoso e crédito "Gab Mazzei" com @.
  - `ref-01.jpg`, `ref-09.jpg` (nome "Igreja dos Filhos", "Bp. Eloi Lopes"): rostos e nomes reais.
  - `telao-07.jpg`: rosto de pessoa nomeada ("Valter Rodrigues") com @ de Instagram. `telao-17.jpg`, `telao-03.jpg`, `telao-15.jpg`: nomes de igrejas e de pastor ("Pr. Fabian").
  - `telao-09.jpg`: tem marca XMP "Todos os direitos reservados."
- Risco (linguagem simples): são peças públicas de divulgação, então o risco de privacidade é baixo. O problema é de direitos: rostos de pessoas reais e artes de terceiros (com aviso de direitos reservados) dentro de um repositório que vai para outra pessoa. Se alguém reclamar, o dono do kit é quem responde. O `LEIA-ME-REFERENCIAS.md` já avisa "só estudo, não republicar", o que ajuda, mas não elimina o ponto.
- Como corrigir (CEO decide):
  1. Mínimo recomendado: tirar `ref-05` (única com possível telefone) e `ref-14` (rosto reconhecível de personagem famoso) e `telao-09` (marca "todos os direitos reservados"), mantendo a tabela só com a descrição, como foi feito com `ref-02`/`telao-11`.
  2. Mais seguro: manter só as descrições nas tabelas e a pessoa que recebe o kit busca as próprias referências.
  3. Se ficar como está, tudo bem para uso privado entre duas pessoas de confiança, desde que o CEO assuma que são imagens de terceiros.
- Corrigir também a inconsistência: `.claude/agents/web-designer.md:10` e `cerebro/cofre/02-Padroes/Artes de evento no estilo das referencias.md:12` ainda mandam abrir "ref-01 … ref-16", mas a `ref-02` não existe mais (o agente tentaria abrir um arquivo ausente).
- Categoria: privacidade/LGPD e propriedade intelectual (fora do OWASP).

**[MÉDIO-2] Kit: a etapa 2 do `instalar.sh` reescreve arquivos do próprio repositório com o caminho do computador de quem instala**
- Onde: `instalar.sh:104-125` (troca `__PASTA_AGENCIA__` pelo caminho do kit em todos os arquivos de texto, exceto `.git`, `node_modules`, `modelos`); marcador presente, por exemplo, em `conhecimento/frases-0600-padrao-exato.md:11`, `ferramentas/frase-0600/gerar.py:13`, `global/tarefas-agendadas/gancho-do-dia.md`.
- Risco: se o CEO (ou a outra pessoa) rodar o instalador dentro do clone do repositório e depois fizer `git add -A` e `git commit`, o caminho pessoal (`/Users/marcusbrito/...`) entra no histórico. É exatamente o dado que o kit não pode ter. O `.caminho-instalado` está no `.gitignore`, mas os arquivos reescritos não.
- Como corrigir: (a) no MANUAL/INSTALAR.md, avisar "instale numa cópia e nunca faça commit dessa pasta", ou (b) o instalador roda `git update-index --assume-unchanged` nos arquivos alterados, ou (c) a cópia de trabalho fica em outra pasta (ex.: o kit é copiado para `~/AgenciaIADream` e o clone fica intocado). Antes de qualquer push futuro, repetir a busca `git grep -n '/Users/\|/Volumes'`.
- Categoria: A02 (configuração) / vazamento acidental.

**[MÉDIO-3] Camada do dono: o nome do repositório no GitHub (`edit-ia-pro-pessoal`) é diferente do que o instalador do kit procura (`agencia-ia-dream-dono`)**
- Onde: remote do repositório 2 aponta para `.../edit-ia-pro-pessoal`; `instalar.sh:241` procura `<usuário>/agencia-ia-dream-dono`.
- Risco: não é falha de segurança, é falha funcional que esconde problema: no computador novo o instalador não acha a camada, pula a etapa em silêncio e o EDIT IA PRO não é instalado, sem mensagem de erro.
- Como corrigir: renomear o repositório no GitHub para `agencia-ia-dream-dono` (Settings > Rename; o GitHub redireciona o nome antigo) e depois `git remote set-url origin ...`, ou então trocar o nome em `instalar.sh:241`. Escolher um dos dois antes do push do commit 7fd8d2f. Atualizar também a frase genérica `<este-repositorio>` em `LEIA-ME-GITHUB.md`.

### BAIXO

**[BAIXO-1] Repo 2: o commit 7fd8d2f foi feito com o nome real e o nome do computador do dono**
- Evidência: `git log --format` mostra autor "Marcus Brito" com e-mail `marcusbrito@MacBook-Air-de-Marcus.local`. O commit antigo 73f7242 já usava `noreply@example.invalid`.
- Risco: baixo, o repositório é privado e só do CEO. Mas vaza nome + nome da máquina, e é o único dado pessoal do CEO que encontrei no repositório 2.
- Como corrigir (ainda não foi enviado, então é seguro): `git commit --amend --reset-author` depois de `git config user.name/user.email` com o mesmo `noreply@example.invalid`, antes do push.

**[BAIXO-2] Kit: `DONO_REPO_LOCAL` e a pasta `~/.agencia-dono` podem fazer o instalador rodar código de uma pasta qualquer**
- Onde: `instalar.sh:237-238, 247-248, 252-255`.
- Análise: com `DONO_REPO_LOCAL=/caminho` o instalador pula a checagem de conta, clona essa pasta e executa `bash instalar-dono.sh` dela. Quem define essa variável já controla o ambiente da pessoa, então não é uma nova porta de entrada. O risco real é indireto: a IA (Claude) rodando o instalador poderia ser induzida, por um texto hostil, a definir a variável. Também, se `~/.agencia-dono` existir sem `.git`, o clone falha mas o script `instalar-dono.sh` que estiver lá dentro ainda é executado (linha 252).
- Como corrigir: remover a variável do script público (deixar só em uma cópia de teste), ou exigir `--teste` e imprimir o caminho antes de executar; e só executar `instalar-dono.sh` se o clone/pull teve sucesso e `git -C "$DONO_DIR" remote get-url origin` bate com o repositório esperado.

**[BAIXO-3] Kit: a etapa 4 do instalador altera `~/.claude/settings.json` e `~/.claude/CLAUDE.md` sem perguntar**
- Onde: `instalar.sh:174-205`. Faz backup datado e respeita `--sem-cerebro`; está dito no cabeçalho, no MANUAL (seção 3) e no INSTALAR.md. Mesmo assim, instalar ganchos que rodam a cada pedido merece uma confirmação explícita (`confirma`), e cada execução cria mais um `settings.json.bak-*` mesmo sem mudança.
- Como corrigir: acrescentar `confirma "Instalar os ganchos do cérebro em ~/.claude?"` antes da linha 175 e só fazer backup quando houver mudança.

**[BAIXO-4] Kit: o servidor do escritório pode cair com um endereço malformado**
- Onde: `escritorio/servidor.mjs:368` (`decodeURIComponent` fora de `try`). Um pedido para `/%` lança URIError e derruba o processo. Só afeta o próprio computador (escuta só em 127.0.0.1), por isso BAIXO.
- Como corrigir: envolver em `try/catch` e devolver 400.

**[BAIXO-5] Kit: nomes de arquivo ainda sugerem os horários da rotina real**
- Onde: `ferramentas/frase-0600/`, `ferramentas/carro-0830.py`, `conhecimento/frases-0600-padrao-exato.md`, `.claude/agents/especialista-frases.md:15`, `cerebro/cofre/02-Padroes/Cartao de frase identico ao video base.md`, `cerebro/cofre/06-Aprendizados/Ferramenta rapida de video falado ainda lenta.md`. Não há horário real em tabela, pilar real nem cliente; só o 06:00 e o 08:30 no nome. Se isso incomoda, renomear (`frase-cartao/`, `video-falado.py`) e ajustar as referências.

**[BAIXO-6] Kit: faltam avisos explícitos que o CEO pediu**
- `MANUAL.md` e `COMECE-AQUI.md` dizem que cada pessoa usa as próprias chaves e contas (MANUAL:7, 38, seção 9; COMECE-AQUI:9) e que o EDIT IA PRO é produto à parte (MANUAL seção 9; `instalar.sh:262`). Falta dizer com todas as letras que o repositório do dono é privado e NÃO deve ser compartilhado; hoje só aparece "a licença vale só para os seus computadores: não repasse" (MANUAL Parte B, passo 4). Sugestão de frase na Parte B: "O repositório da camada do dono é só seu: nunca o convide para outras pessoas nem o torne público."
- O kit também não tem arquivo de licença próprio. Para uso entre duas pessoas de confiança funciona, mas vale um `LICENSE` (ou uma linha no `LICENCAS.md`) dizendo que o método é de uso privado.

**[BAIXO-7] Repo 2: `.gitignore` poderia ser mais amplo**
- Cobre `.env`, `.env.*`, `segredos.env`, `.venv/`, `Videos/`, `*.log`. Faltam `*.pem`, `*.key`, `.DS_Store` já está. Sem impacto hoje (0 arquivos desse tipo rastreados), mas barato de acrescentar.

**[BAIXO-8] Repo 2: `instalar.py` do EDIT IA PRO pode apagar skills antigas `sc-*`**
- Onde: `instalar.py:658-672` (`tirar_sala_antiga`). Só apaga pastas com os nomes exatos e `SKILL.md` correspondente, e o `instalar-dono.sh` só o chama quando `~/.claude/skills/editor-video` ainda não existe. Antes de instalar num computador que já tenha essas skills, conferir. Não há backup.

## O que deu limpo (com evidência)

### Repositório 1: kit (441 arquivos rastreados, 1 commit, autor placeholder `kit@example.invalid`)
- Segredos: busca de padrões (`sk_`, `sk-`, `AKIA`, `ghp_`, `github_pat_`, `xox`, `AIza`, `hf_`, `-----BEGIN`, `Bearer`, JWT, URL com `usuário:senha@`) na árvore (`git grep -I` e `-a` incluindo binários) e no histórico (`git log -p --all`): 1 ocorrência, que é falso positivo: `.claude/agents/dev-seguranca.md:25` (lista de padrões de busca). Busca por `api_key/secret/password/token = valor` com 12+ caracteres: 0.
- Arquivos sensíveis: `git ls-files` só tem `segredos.env.exemplo`, e todas as linhas dele estão vazias (verificado: 0 linhas `CHAVE=valor`). Nenhum `.env`, `.pem`, `.key`, `config.json` real.
- Dados pessoais e de cliente: `marcus`, `brito`, `schroeder`, `eduardo`, `cheirin`, `casacerta`, `@schroedereduardo`: 0 ocorrências. `/Users/`, `/Volumes`, `192.168`: 0. E-mails: 0. Telefones: 0. `vaz` como palavra: 0 (as 30 linhas de "vaz" são partes de palavras como "vazio"). `clientes/` só tem `_modelo/` (3 arquivos em branco). Nomes de agentes em `escritorio/nomes-agentes.json` são genéricos.
- "igreja" (22 linhas em 8 arquivos) e "influenciadores" (2): são o nicho/exemplo de método (artes de evento e telão, texto do agente de podcast), não dado de cliente.
- Rotina real: nenhum horário 06:00/08:30/12:00/16:00/18:00 em tabela (grep em `clientes`, `global`, `.claude/commands`, `PROJETO.md`: 0). `grade-de-conteudo.md:32` e `conhecimento/ganchos/README.md:20` usam `[horário 1]… [horário 5]` e `[horário do vídeo falado]`. Todos os "pilares" estão em colchetes (`[pilar 1 · pilar 2 …]`) em 12 arquivos; nenhum pilar real. Só os nomes de arquivo (BAIXO-5) lembram a rotina.
- Mídia e produtos pagos: 0 arquivos `.mp4/.mov/.wav/.mp3/.m4a/.psd/.pdf/.zip/.onnx`; nenhuma skill além de `global/skills/motion-agencia` (própria). 0 ocorrências de SHK, sistemajarvis, "Chip Editor", "Sala de Corte". Maior arquivo 1,7 MB (textura CC0).
- Imagens: `ref-02` e `telao-11` não existem na árvore (`git ls-files | grep` = 0) e não existem em nenhum objeto do repositório (`git rev-list --objects --all | grep -cE 'ref-02|telao-11'` = 0). As tabelas `conhecimento/artes-evento-igreja.md:9` e `artes-telao-igreja.md:30` mantêm só a descrição ("imagem NÃO incluída no kit") e nenhuma aponta para o arquivo. Restam 34 imagens (15 + 19).
- EXIF/XMP das 34: 21 têm bloco EXIF, mas só com tags estruturais (orientação, resolução, posicionamento YCbCr); nenhuma tem Make, Model, Software, Artist, data nem GPS (confirmado lendo as tags do IFD, sem apontador GPS `0x8825`). XMP em 3: `ref-04` (marca "composto com IA"), `telao-09` ("Todos os direitos reservados"), `telao-12` (título "Bienvenidos - 6"). `ref-08` e `ref-12` têm só selo C2PA de gerado por IA. Nenhum dado pessoal nos metadados.
- Instalador e hooks: `instalar.sh` passa em `bash -n`; download do whisper com commit e SHA-256 fixados (linhas 74-91), `brew install` só com confirmação, sem `sudo`, sem `rm -rf`, sem `curl | sh`. Hooks do cérebro e do escritório só rodam `node hook.mjs` e `python3 cerebro.py` locais; o curador usa `--allowedTools Read,Write,Edit,Glob,Grep` restrito ao cofre (`cerebro.py:336`). `ferramentas/*.sh` sem comandos perigosos.
- Segredos pelo instalador: `~/.maquina-4h/segredos.env` criado com `chmod 600` e vazio (`instalar.sh:133-137`), nunca sobrescrito.

### Etapa 8 do `instalar.sh` e `instalar-dono.sh` (item 3 do pedido)
- `--sem-dono` é respeitado (`instalar.sh:234-235`, pula tudo e não imprime nada sobre repositório).
- `gh api user` e `gh repo view "$GH_USER/agencia-ia-dream-dono"` consultam sempre o namespace da própria conta de quem instalou; se a conta for outra, o repositório não existe e a etapa termina sem imprimir nada (saídas vão para `/dev/null`). Quem não tem a conta do dono ou o `gh` logado também fica sem mensagem. `INSTALAR.md:22` ainda manda a IA não citar nenhum repositório.
- Vazamento do nome: o texto `agencia-ia-dream-dono` aparece só em `instalar.sh:241`. O nome do usuário do dono não aparece no kit (0 ocorrências de `marcus`). Uma terceira pessoa precisaria adivinhar o usuário do GitHub do dono para tentar abrir esse repositório, e repositório privado responde 404 a quem não tem permissão. Risco aceitável: o nome revela apenas que existe uma "camada do dono" (também dito no MANUAL). Ressalvas: depende de o repositório continuar privado e de o dono nunca convidar ninguém (BAIXO-6). Como o nome real hoje é outro (MÉDIO-3), o nome do código nem existe no GitHub.
- `instalar-dono.sh`: só copia preferências sem sobrescrever (`[ -e "$d" ]`), então é idempotente e não precisa de backup; não usa `sudo`. Executa `instalar.py` apenas com "sim" digitado ou `--com-editpro`; com `--sim` não instala o EDIT IA PRO sozinho (linha 51: `elif [ "$SIM" = 0 ]`). Sem terminal interativo, `read` falha e o padrão é "não". Já instalado (`~/.claude/skills/editor-video` existe), não faz nada.
- Backups e idempotência do `instalar.sh`: `settings.json`, `CLAUDE.md` e `cerebro.py` têm backup datado antes de mudar (linhas 158, 182, 202); cofre existente não é sobrescrito (cria `Dream-kit-novo`); `config.json` e `segredos.env` existentes não são tocados; ganchos não são duplicados (`if cmd in ja: continue`).

### Servidor do escritório (item 4, por leitura de `escritorio/servidor.mjs`)
Continua como foi pedido:
- Escuta só em `127.0.0.1` (linha 396).
- Todas as rotas exigem `Host` igual a `localhost:5173`, `127.0.0.1:5173` ou `[::1]:5173`, senão 403 (264-265, 367).
- `POST /pedido` exige `Host` + `Origin` iguais, cabeçalho `X-Pedido-Escritorio: 1` e `Content-Type: application/json`, limite de 20 000 bytes, agente validado contra a lista e ambiente do filho sem `ANTHROPIC_*`/`CLAUDE*` (267-292). Sem cabeçalhos CORS.
- `GET /arquivo` só serve dentro de `entregas/` e `VIDEOS-PRONTOS/` com `path.resolve` + prefixo (343-346). Arquivos estáticos só dentro de `escritorio/`.
- Tailscale é opt-in (`ESCRITORIO_TAILSCALE=1`, 402), escuta apenas nos IPs 100.64.0.0/10 e nunca em `0.0.0.0`; só então acrescenta esses IPs ao `HOSTS_OK`. Observação: com Tailscale ligado, qualquer aparelho da sua rede Tailscale pode mandar pedidos ao Claude (sem senha). Aceitável para uso próprio; não compartilhar a rede (nós compartilhados) com terceiros.

### Repositório 2: camada do dono (311 arquivos, 2 commits)
- Segredos: mesma busca de padrões na árvore (incluindo binários com `-a`) e no histórico (`git log -p --all`, `git grep -a`): 0 ocorrências. A única linha parecida é `editor-video/README.md:217-219`, que são placeholders `cole_sua_chave_aqui` do produto.
- Chave do CEO misturada nos arquivos do EDIT IA PRO: **não encontrei**. Nenhum `.env`, `config`, cache, `segredos`, `.pem`, `.key`, `.db`, `.sqlite`, `.DS_Store` ou `._*` rastreado ou ignorado presente (`git status --ignored` vazio; `find` sem resultado). O código lê chaves de variáveis de ambiente, não de arquivo dentro do repositório. `editor-video/.gitignore` e o `.gitignore` da raiz cobrem `.env`.
- Dado pessoal do CEO: 0 ocorrências de `marcus`, `brito`, `/Users/marcusbrito`, `/Volumes`, `schroeder`, `casacerta`, `cheirin` em arquivos e no histórico, exceto o autor do commit 7fd8d2f (BAIXO-1). `/Users/ana/...` em `editor-video/README.md:170` e `SKILL.md:275` é exemplo do fornecedor.
- Conteúdo do produto (não é dado do CEO): e-mail de suporte do fornecedor `suporte@sistemajarvis.com` (`helpers/elevenlabs_api.py:45`, `fetch_images.py:43`, `gen_image.py:40`); e-mails de autores nas licenças (`YUNET_LICENSE.txt:3`, `sfx/licencas/whoosh.txt:10`, `sfx.json:13`); exemplos fictícios `a@b.com`, `anything@anything.tld` em `conferir_dados.py`; telefone de exemplo `(11) 91234-5678` em `conferir_dados.py:13`; nomes de arquivo `DJI_20260928…MP4` em `EXEMPLOS/lote-ganchos/LEIA.md`. Nenhum número real.
- 15 `preferencias/*.md`: 225 linhas, sem nome, e-mail, telefone, link, horário ou cliente; só usam o papel "CEO". `Mensagem do pacote no WhatsApp.md` cita a variável `WHATSAPP_PARA`, não o número.
- Vídeos: 13 `.mp4` (12 em `EXEMPLOS/` e `teste/video-de-teste.mp4`), todos com data de arquivo 30/10 (do pacote do fornecedor), metadados só de encoder (Lavf), sem GPS, localização ou nome; `strings` sem "marcus". Frames de 3 vídeos mostram o mesmo apresentador do produto (barbudo de óculos), compatível com conteúdo do fornecedor; não consegui confirmar a identidade dele.
- PDF `celular/EDIT-IA-PRO-CELULAR.pdf`: sem autor; gerado por navegador.
- `.gitignore`/`instalar-dono.sh`/`LEIA-ME-GITHUB.md`: `LEIA-ME-GITHUB.md` diz que o repositório é privado, só do dono da licença, não pode ser público nem ter convidados nem ser colocado no kit, e que chaves seguem por AirDrop/gerenciador de senhas.

### Licenças e separação (item 5)
- `LICENCAS.md` do kit lista Kenney (CC0), Quaternius (CC0), Roboto (Apache 2.0), Archivo Black e JetBrains Mono (OFL), three.js (MIT). Conferi que os textos citados existem: `kenney-furniture-kit/License.txt`, `pacotes/LICENCAS.md`, `modelos/LEIA-ME.txt`, `LICENSE-Roboto-Apache-2.0.txt`, `OFL-ArchivoBlack.txt`, `OFL-JetBrainsMono.txt`, `LICENSE-three.js-MIT.txt` (7 de 7). Declara que EDIT IA PRO, hyperframes, media-use etc. NÃO estão no kit.
- O repositório 2 não está incluído no repositório 1 (0 arquivos de `editor-video/`, SFX, `.onnx`, helpers) e o kit só o cita pelo nome da etapa 8, sem URL nem usuário. O repositório 2 mantém `LICENSE.md` ("Todos os direitos reservados", SHK Soluções Digitais LTDA), `THIRD_PARTY_NOTICES.md` e as licenças por fonte (OFL) e por som (`assets/sfx/licencas/*`, `woven/LICENCA.md`).

### `.gitignore` (item 6)
- Kit: `segredos.env`, `.env`, `*.env` (com exceção do `.exemplo`), `.env.*`, `*.pem`, `*.key`, `entregas/`, `VIDEOS-PRONTOS/`, `clientes/*/` (com `!clientes/_modelo/`), `escritorio/pedidos/`, `eventos.jsonl`, `.claude/settings.local.json`, mídia (`*.mp4 *.mov *.m4a *.mp3 *.wav`), `.caminho-instalado`. Adequado.
- Repo 2: ver BAIXO-7.

### MANUAL e COMECE-AQUI (item 7)
- Nada inseguro: o MANUAL abre com aviso para ler o `instalar.sh` antes e só instalar kits de quem se confia; manda nunca colar a chave do Edits em arquivo do projeto nem no GitHub (seção 4.3); `INSTALAR.md` manda a IA nunca imprimir chaves, nunca fazer push e perguntar antes de brew/downloads/`~/.claude`.
- Confirmado: cada pessoa usa as próprias chaves/contas ("Tudo aqui é com a SUA conta", seção 4; `segredos.env.exemplo:2`); EDIT IA PRO é produto à parte ("cada pessoa compra o seu", seção 9 e `instalar.sh:262`). Falta só a frase explícita sobre não compartilhar o repositório do dono (BAIXO-6).

## O que NÃO consegui conferir
- O que já está no GitHub: o commit 73f7242 do repositório 2 foi enviado antes; não consultei o GitHub (sem rede de propósito). Como o 7fd8d2f só acrescenta preferências, script e textos, e 73f7242 passou na mesma varredura, não vejo risco, mas não validei o estado online nem se o repositório está realmente privado.
- Instaladores não foram executados (só leitura + `bash -n`), então o comportamento em tempo de execução (ex.: `gh repo view` com contas reais, `instalar.py` baixando ferramentas) não foi testado.
- Imagens: vi 17 das 34 por amostragem (ref-01, 03, 04, 05, 06, 07, 09, 10, 11, 13, 14, 15, 16; telao-03, 07, 09, 12, 13, 15, 17, 20); as demais só pelos metadados. O telefone de `ref-05` não está legível o suficiente para confirmar os dígitos.
- Binários não inspecionados internamente: `.glb`/`.gltf`/`.png` do kit, `.ttf`/`.woff2`, `.onnx`, `.wav` do repo 2 (só busca de texto com `-a`, sem metadados específicos). Áudio e quadros dos 13 vídeos não foram revisados além de 3 frames e metadados.
- Termos de compra do EDIT IA PRO: não tenho o contrato. Não sei quantos computadores a licença permite nem se guardar uma cópia em repositório privado do próprio GitHub é permitido. O `LICENSE.md` proíbe "redistribuir"; um repositório privado só do licenciado é, em geral, defensável, mas o CEO deve confirmar com o fornecedor.
- Auditoria linha a linha do código do fornecedor (`helpers/`, `instalar.py`, `install.py`): só busquei padrões perigosos (`sudo`, `curl | sh`, `eval`, `shell=True`, `os.system`); o único `curl | sh` é uma mensagem de ajuda em `install.py:507`, não é executado.
- Notas do cofre do kit (~100 `.md`): varridas por busca de nomes, números, e-mails, IDs e handles (todas limpas), mas não lidas uma a uma.

## Próximos passos (em ordem)
1. CEO decide sobre as imagens (MÉDIO-1): recomendo tirar `ref-05`, `ref-14`, `telao-09` e ajustar as tabelas, e corrigir "ref-01 … ref-16" em `web-designer.md:10` e na nota do cofre.
2. Resolver o nome do repositório do dono (MÉDIO-3) e acertar o autor do commit 7fd8d2f (BAIXO-1), depois enviar o repositório 2.
3. Mitigar o ponto do caminho local (MÉDIO-2) com um aviso no MANUAL ou ajuste no instalador; rodar `git grep -n '/Users/\|/Volumes'` no kit antes de cada novo push.
4. Itens BAIXO (BAIXO-2, 3, 4, 6) podem ir numa rodada seguinte pelo `desenvolvedor`; BAIXO-5 só se quiser esconder a rotina.
5. Nada será publicado sem o OK do CEO.
