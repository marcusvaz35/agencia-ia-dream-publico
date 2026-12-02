# Revisão de segurança e privacidade — Kit Agência IA Dream (antes do push)

Data: 15/11/2026 · Revisor: dev-seguranca · Alvo: `/Users/marcusbrito/Projetos/agencia-ia-dream-kit/` (1 commit, `330c46a`, 440 arquivos, 49 MB). Só leitura; nada foi alterado.
Nenhum valor de segredo é citado neste relatório.

## Veredito: NÃO APTO para o push **como está** (APTO depois de corrigir 1 item e decidir 1)

Segredos: nenhum encontrado, nem na árvore nem no histórico. O que impede o push agora é pequeno e rápido de resolver:
1. Nome de cliente (CasaCerta) numa nota do cofre, que o CEO mandou deixar fora (achado ALTO-1).
2. Decisão do CEO sobre as imagens de referência de terceiros, que trazem telefone, endereços, @ de Instagram e rostos de pessoas reais (achado ALTO-2).

Como o repositório tem um único commit local e ainda não foi enviado, a correção é simples. Edite os arquivos e recrie o commit (`git commit --amend`, depois `git reflog expire --expire=now --all && git gc --prune=now`). Assim o texto antigo não fica no histórico.

---

## Achados

### ALTO

**[ALTO-1] Nome de cliente real no cofre**
- Onde: `cerebro/cofre/05-Stack/MiroFish e agente Oraculo.md:20`.
- O que é: a linha cita "CasaCerta" e o caminho `entregas/oraculo/sementes/2026-11-12-casacerta-semente.md`, além do plano de gasto da simulação do cliente. O CEO decidiu que casacerta fica fora do kit.
- Risco: a outra pessoa passa a saber que a Agência atende esse cliente e o que foi planejado para ele. Fica no histórico git para sempre se for enviado.
- Corrigir: trocar por "Cliente Exemplo" e `entregas/oraculo/sementes/<data>-cliente-semente.md`. Depois recriar o commit, como descrito acima. Rode de novo a busca por `casacerta|CasaCerta` (hoje só esta linha aparece).
- Categoria: LGPD / confidencialidade de cliente.

**[ALTO-2] Imagens de referência de terceiros com dados pessoais legíveis (decisão do CEO)**
  - (detalhes com nomes, contatos e endereços tirados da cópia pública; o original fica no HD)
  - Metadados: `telao-09.jpg` tem a marca "Todos os direitos reservados" no XMP. `ref-04.jpg` está marcada como composição com IA. Os demais têm EXIF/XMP só técnico (software de edição, "Screenshot"). **Não achei GPS, nome de pessoa nem modelo de aparelho** nos metadados. O "GPS" detectado em `telao-07` é falso positivo (bytes aleatórios do JPEG).
- Risco: três frentes. (a) LGPD, por dado pessoal de terceiros (telefone, rosto, nome) repassado sem base. (b) Direitos autorais das artes, que o próprio `LEIA-ME-REFERENCIAS.md` já reconhece como de terceiros. (c) Se o repositório virar público ou for repassado, a Agência fica como a origem da cópia.
- Corrigir (opções, o CEO escolhe): (1) tirar as imagens do kit e deixar só a lista de links/descrições, com o campo "coloque as suas referências aqui"; (2) manter só as que não têm dado pessoal (por exemplo `ref-08`, `ref-10`, `ref-16`, `telao-08`, `telao-12`) e remover `telao-11`, `ref-02`, `ref-05`, `ref-11`, `ref-15`, `ref-14`; (3) manter tudo, aceitando o risco por ser privado e para estudo, com o aviso que já existe. Eu recomendo no mínimo remover `telao-11` (telefone) e `ref-02` (captura de rede social).
- Categoria: LGPD / propriedade intelectual.

### MÉDIO

**[MED-1] Rotina e decisões de cliente real com nome trocado por "Cliente Exemplo"**
- Onde: `cerebro/cofre/02-Padroes/Editor de palestras - cortes de impacto.md:30` (e seguintes). A seção "1º corte real entregue" traz o gancho e o conteúdo da fala real do evento do cliente, durações e pendências. Outros pontos: `.claude/agents/editor-viral-podcast.md:13`, `.claude/agents/especialista-ganchos.md:53` (rodízio fixo de 5 pilares, horários), `.claude/commands/gancho-do-dia.md:7`, `cerebro/cofre/02-Padroes/Editor Viral AI - inteligencia do editor de podcasts.md:19`, `.claude/agents/especialista-frases.md:50`.
- Risco: o nome foi trocado, mas a rotina (horários 06:00/08:30/12:00/17:00/18:00, pilares fé/franquia/empresário, tom) é identificável como a de um cliente real. A nota descreve conteúdo de uma palestra real.
- Corrigir: decidir se isso é método (pode ficar) ou rotina de cliente (generalizar). Sugestão: transformar a seção "1º corte real" numa lição genérica, sem o tema da fala, e deixar os pilares como exemplo de nicho.
- Categoria: LGPD / confidencialidade.

**[MED-2] IP da rede local e dados do ambiente do CEO em notas do cofre**
- Onde: `cerebro/cofre/03-Decisoes/Agencia online sem depender do Mac e escritorio em TV.md:14` (IP de rede local do Mac do CEO). Mesma nota, linhas 18-20: plano do Tailscale, conta e senha de administrador. `cerebro/cofre/05-Stack/Remote Control e envio de arquivos ao celular.md:27` (iCloud do CEO sem espaço, diagnóstico da máquina). `cerebro/cofre/05-Stack/Ferramentas para economizar tokens.md:19` (nome de arquivo de backup do `~/.claude`).
- Risco: baixo isoladamente (IP privado), mas a lista do CEO inclui IP e dados pessoais. Mostra detalhes da máquina e das contas dele.
- Corrigir: trocar o IP por `<IP do Mac>` e generalizar as linhas sobre o iCloud/conta do CEO.
- Categoria: privacidade.

**[MED-3] Servidor do escritório: sem checagem do cabeçalho Host (DNS rebinding) + abre também na rede Tailscale automaticamente**
- Onde: `escritorio/servidor.mjs:265-267` (proteção do `POST /pedido`) e `:389-402` (escuta em localhost e em todo IP `100.64/10`).
- O que está certo: escuta em `127.0.0.1`, nunca `0.0.0.0`. O `POST /pedido` exige o cabeçalho `X-Pedido-Escritorio: 1`, `Content-Type: application/json` e Origin igual ao Host. O texto do pedido vai em `spawn` com argumentos (não passa por shell). `/arquivo` e arquivos estáticos resolvem o caminho e bloqueiam `..`. O `.html` sai como texto puro.
- Fragilidade: a "mesma origem" compara Origin com o próprio cabeçalho Host, sem exigir que o Host seja `localhost`/`127.0.0.1`. Um site malicioso aberto no navegador pode usar DNS rebinding para chegar em `:5173`, e o pedido passa. O pedido roda `claude --permission-mode auto` com a máquina do usuário. Além disso, `/estado`, `/cerebro`, `/pedidos` e `/arquivo` não têm autenticação.
- Segundo ponto: se a outra pessoa tiver Tailscale, qualquer aparelho da tailnet dela alcança o `POST /pedido`. No Mac do CEO isso é uma decisão dele; no kit é um comportamento surpresa para quem instalar.
- Corrigir: (1) rejeitar a requisição se `Host` não for `localhost:5173` ou `127.0.0.1:5173` (e os IPs Tailscale, se mantidos). (2) Colocar a escuta Tailscale atrás de uma variável de ambiente (`ESCRITORIO_TAILSCALE=1`), desligada por padrão no kit. (3) Opcional: um token aleatório em arquivo local para o `/pedido`.
- Categoria: A01 / A02.

**[MED-4] Licenças das fontes não acompanham os arquivos**
- Onde: `ferramentas/caixinha-instagram/fontes/Roboto-*.ttf` (Apache 2.0) e `global/skills/motion-agencia/kit/fonts/archivo-black.woff2`, `jetbrains-mono-400.woff2` (OFL). Não existe nenhum arquivo de licença para elas (busquei `LICENSE`/`OFL`/`licen*` em todo o kit; só existem `escritorio/modelos/pacotes/LICENCAS.md`, `escritorio/modelos/pacotes/kenney-furniture-kit/License.txt` e `escritorio/modelos/LEIA-ME.txt`).
- Risco: Apache 2.0 e OFL pedem que o texto da licença acompanhe a redistribuição. Não é risco de segurança, é conformidade.
- Corrigir: acrescentar `LICENCAS-FONTES.md` (ou a pasta de licenças originais) com Roboto Apache 2.0, Archivo Black OFL 1.1 e JetBrains Mono OFL 1.1, com a origem de cada uma. Não consegui confirmar a procedência exata de cada arquivo `.ttf`/`.woff2` (veja a seção "Não consegui conferir").
- Categoria: A03 / licenças.

**[MED-5] Dependências baixadas sem versão fixa**
- Onde: `global/skills/motion-agencia/references/fluxo.md:5-12` (`npx hyperframes ...` sempre baixa a última versão); `ferramentas/mirofish/LEIA-ME.md:4` e `MANUAL.md:200` (`git clone` do MiroFish, projeto de terceiros, sem commit fixado); `instalar.sh:74` (download do modelo whisper de `huggingface.co` sem checagem de hash).
- Risco: cadeia de suprimentos. Uma versão nova (ou comprometida) roda na máquina da pessoa, na hora. O kit não tem `package.json` nem lockfile (não há dependências npm instaladas pelo kit, então `npm audit` não se aplica).
- Corrigir: fixar versões (`npx hyperframes@<versão testada>`, `git clone` + `git checkout <commit>`) e registrar o SHA-256 do `ggml-small.bin`.
- Categoria: A03.

### BAIXO

**[BAIXO-1] Three.js carregado de CDN sem `integrity` (SRI).** `escritorio/index.html:10-11` (e as páginas de teste `teste-*.html`, `ver-*.html`). A versão está fixada (0.160.0), o que é bom. Sem SRI, se o jsDelivr fosse comprometido, o código rodaria na página do escritório. A página também avisa o CDN do IP do usuário. Corrigir: baixar o three.js para dentro do kit (licença MIT, incluir) ou aceitar o risco.

**[BAIXO-2] Atribuição de uma conta de Instagram de terceiro.** `conhecimento/motion-em-codigo-estilo-hud-verde.md:3` e `cerebro/cofre/02-Padroes/Explainer 3D maquina de edicao (referencia do CEO).md:12` citam o @ de um criador de referência e o nome do arquivo baixado. Não é dado do CEO, mas é dado de terceiro. Corrigir: trocar por "perfil de referência".

**[BAIXO-3] O instalador reescreve arquivos do kit com o caminho da pessoa** (`instalar.sh`, passo 2, troca `__PASTA_AGENCIA__` por `$KIT` em 8 arquivos). Se a pessoa depois der `git commit`, ela mesma vai enviar o próprio caminho (`/Users/<ela>`) ao repositório. Ele adiciona `.caminho-instalado` ao `.gitignore`, mas não os arquivos alterados. Corrigir: avisar no MANUAL ("não faça commit dos arquivos ajustados pelo instalador") ou trocar por uma variável de ambiente (`$AGENCIA_DIR`).

**[BAIXO-4] `.gitignore` poderia cobrir mais.** Faltam `.claude/settings.local.json`, `*.log`, `.env.*`/`*.pem`/`*.key` e `.caminho-instalado` (o instalador acrescenta sozinho). `*.env` cobre `segredos.env`, e `!segredos.env.exemplo` mantém o exemplo.

**[BAIXO-5] Notas do cofre entram no contexto da IA.** `cerebro.py` (`buscar`, em torno das linhas 130-160) injeta trechos de notas no contexto a cada pedido. As notas vêm do kit, de quem a pessoa já confia, então é aceitável. Mas qualquer nota com instrução maliciosa influenciaria a IA. Vale avisar a pessoa para revisar o kit antes de rodar `instalar.sh`.

---

## O que conferi e deu limpo

- **Segredos na árvore e no histórico**: busquei `sk-`, `sk_live/test`, `gho_`, `ghp_`, `ghs_`, `AIza`, `xox*`, `AKIA`, `hf_`, `Bearer <valor>`, `-----BEGIN`, `api_key`, `token`, `password`, strings base64 longas (≥60). Só apareceram nomes de variável e texto de instrução. O histórico tem 1 commit, 1 branch (`main`), sem tags, stash nem remotos, então a árvore e o histórico são o mesmo conteúdo.
- `segredos.env.exemplo`: todos os valores vazios (ElevenLabs, WhatsApp). Diz que cada pessoa usa as próprias contas. Os scripts leem `~/.maquina-4h/segredos.env` (fora do kit). O instalador cria o arquivo com permissão 600 e não sobrescreve um existente. `ferramentas/voz-elevenlabs.mjs` não imprime a chave.
- Nenhum arquivo `.env`, `.pem`, `.key`, `eventos.jsonl`, `entregas/`, `VIDEOS-PRONTOS/`, vídeo/áudio (`mp4/mov/m4a/mp3/wav`) versionado. Nenhum `._*` nem `.DS_Store`. Nenhum arquivo maior que 1,7 MB (os maiores são texturas PNG do Quaternius). Nada de `node_modules`/`.venv`.
- Dados do CEO: nenhuma ocorrência de nome do CEO, sobrenome, usuário do GitHub, e-mail, telefone, `/Users/marcusbrito`, `/Volumes`, `HD 1TB`, "Eduardo", "Schroeder", "@schroedereduardo", "clientes/marcus". Autor e committer do git são genéricos (`Agencia IA Dream Kit <kit@example.invalid>`). `clientes/` só tem `_modelo` (3 arquivos, com `@cliente` de exemplo). O cofre vem sem diário (`07-Sessoes` vazio), sem preferências (`04-Preferencias` vazio) e sem projetos (`01-Projetos` vazio). `.obsidian` só tem configurações de aparência/grafo, sem caminhos.
- `cerebro/sistema/cerebro.py`: usa só a biblioteca padrão do Python e **não faz nenhuma chamada de rede** (sem `urllib`/`requests`/`socket`). O conteúdo das sessões só vai para o `claude -p` (ou `codex exec`) local, que usa o login da própria pessoa. O padrão do kit é `modo: sessao`, em que a própria sessão escreve no cofre e nada sai da máquina. Remove variáveis `ANTHROPIC_`/`CLAUDE_CODE_` antes de chamar o curador. As regras do curador proíbem gravar senhas, tokens, e-mails e telefones. Tem trava de arquivo (`flock`) e o desligamento `SEGUNDO_CEREBRO_OFF=1`.
- `instalar.sh`: sem `curl | sh`, sem `sudo`, sem `rm -rf`. Pergunta antes de instalar programas (`--sim` só responde "sim" aos itens seguros; `--sem-cerebro` evita mexer em `~/.claude`). Faz backup datado de `~/.claude/settings.json` (`.bak-AAAAMMDD-HHMMSS`, linha 167), de `~/.claude/CLAUDE.md` (linha 187) e do `cerebro.py` existente (linha 143). **Mescla** os ganchos sem apagar os que já existem e sem duplicar. Se o JSON for inválido, não mexe. Não sobrescreve o cofre existente (copia para `Dream-kit-novo`). Não sobrescreve o `config.json`, as chaves nem a skill `motion-agencia` já instalada. Termina dizendo que nenhuma chave foi enviada. Único download: o modelo whisper (pergunta antes, com `curl --fail`).
- `global/hooks-cerebro.json` e `.claude/settings.json`: só chamam `cerebro.py` e `escritorio/hook.mjs`, com timeout. O `hook.mjs` só grava um resumo curto (≤ 140 caracteres) em `eventos.jsonl` (que está no `.gitignore`) e nunca bloqueia.
- Ferramentas (`ferramentas/*.sh|*.mjs|*.py`): o único tráfego externo é `api.elevenlabs.io` e `graph.facebook.com`, só quando a pessoa configura as próprias chaves. `osascript` só para notificações e para enviar Enter no WhatsApp (com aviso de permissão de Acessibilidade). `mirofish/iniciar.sh` apaga só `._*` dentro de `repo/`. Não achei exfiltração do cofre, `eval`, `nc`, nem `chmod 777`.
- Servidor: só em `127.0.0.1` (mais Tailscale, ver MED-3), nunca `0.0.0.0`. `/pedido` continua protegido por cabeçalho, tipo de conteúdo e origem. Corpo limitado a 20 KB, texto a 4.000 caracteres e o agente é validado contra a lista de agentes existentes.
- MANUAL.md, COMECE-AQUI.md, INSTALAR.md: dizem que o pacote "traz só o MÉTODO", que "Nenhuma conta, chave ou senha vem no pacote" e que cada pessoa usa as próprias contas. Mandam a pessoa digitar a própria senha do Instagram (a IA nunca pede), usar chave restrita no ElevenLabs, e nunca colar a chave em arquivo do projeto ou no GitHub. Mandam conferir as chaves "sem mostrar os valores". Não instruem a desligar proteções nem a usar a conta do CEO. INSTALAR.md manda o Claude nunca pedir nem imprimir chaves.
- Licenças presentes: Kenney Furniture Kit (CC0, `License.txt` + `LICENCAS.md`), Quaternius Universal Base Characters (CC0, `escritorio/modelos/LEIA-ME.txt`). Three.js (MIT) só por CDN.

## O que não consegui conferir

- **Procedência e licença exata das fontes** (Roboto, Archivo Black, JetBrains Mono): sem metadado de licença, não verifiquei os arquivos binários contra a origem.
- **Texto integral de todos os 440 arquivos**: li por busca de padrões e abri os arquivos críticos (`instalar.sh`, `cerebro.py`, `servidor.mjs`, `hook.mjs`, ganchos, MANUAL/COMECE-AQUI/INSTALAR, notas do cofre com termos suspeitos). Não li cada uma das ~120 notas e agentes linha por linha. Pode haver menção a cliente com palavras que não procurei. Sugiro uma busca final por qualquer nome que o CEO queira proteger.
- **Nome de terceiros no texto das imagens**: li o que ficou legível nas miniaturas e em `telao-11`/`ref-02`. Textos pequenos (por exemplo, legendas de rodapé) podem esconder mais dados. Não rodei OCR.
- **Metadados de imagem**: sem `exiftool` nem PIL, inspecionei EXIF/XMP/IPTC por leitura dos bytes. Para ter certeza, rode `exiftool -all= -overwrite_original` nas imagens que ficarem.
- **Pastas do Mac do CEO e histórico dele**: não toquei no `~/.claude`, no cofre original, no `~/.segundo-cerebro` nem na Agência original (como pedido). Não verifiquei se há segredo ali, só no kit.
- **Execução real**: não rodei o instalador nem o servidor (revisão estática). Não testei o ataque de DNS rebinding; o achado MED-3 vem da leitura do código.
- **Prompt injection e ações do agente em "auto"**: o modo `--permission-mode auto` do pedido pela página depende do classificador do Claude Code. Não avaliei esse classificador.

## Próximos passos (ordem sugerida)

1. Corrigir ALTO-1 (remover "CasaCerta" e o caminho) e decidir ALTO-2 (imagens: remover, filtrar ou manter).
2. Decidir MED-1 (generalizar a nota de palestras e os pilares) e MED-2 (IP e notas de ambiente).
3. Recriar o commit e limpar o reflog. Depois repetir as buscas de segredos e de nomes (`casacerta`, `schroeder`, `marcus`, `brito`, `/Users/`, `192.168`) para confirmar zero ocorrências.
4. Aplicar MED-3 (validar Host e Tailscale opt-in), MED-4 (licenças das fontes) e MED-5 (fixar versões) antes de a outra pessoa instalar. Dá para fazer logo depois do push inicial se o CEO preferir, já que não bloqueiam.
5. Pedir meu OK final depois das correções. Nada vai ao GitHub sem o OK do CEO.
