# Agência IA Dream no Mac novo: passo a passo

Este pacote leva a **inteligência** da Agência e do segundo cérebro para outro Mac: agentes, conhecimento, ferramentas, escritório 3D, fichas e textos dos clientes, skills, memória, ganchos, o cofre do Obsidian e o motor do cérebro.
**Não leva** vídeos, áudios, imagens grandes nem nenhuma senha, token ou login. Os vídeos e sons vão no **HD 1TB**.

Tempo: cerca de 1 hora (ESTIMATIVA: 15 a 25 min do EDIT IA PRO, o resto são logins).

> **Cópia pública (sem login):** baixe o zip em https://github.com/marcusvaz35/agencia-ia-dream-publico/archive/refs/heads/main.zip, descompacte e use a pasta no lugar de `~/Projetos/agencia-ia-dream-dono` nos comandos abaixo. O EDIT IA PRO não vem nela: para ele, use o repositório privado logado no GitHub (passo de clonar abaixo).

---

## Parte 0: no Mac ANTIGO, antes de trocar

1. **Atualize o pacote** (leva 1 minuto). No Terminal:
   ```
   bash "/Volumes/HD 1TB/Agencia IA Dream/ferramentas/sincronizar-github.sh" --commit
   ```
   Ele refaz a cópia, procura senhas e só grava no git do seu Mac. O envio ao GitHub (`git push`) é feito depois da revisão do `dev-seguranca`.
2. **Mande o arquivo de chaves por AirDrop**: no Finder, menu Ir > Ir para a Pasta… e digite `~/.maquina-4h`. Mande o `segredos.env` por AirDrop para o Mac novo.
   Nunca mande esse arquivo por e-mail, WhatsApp ou GitHub.
3. **Anote como o MCP do Edits está ligado**: peça ao Claude "mostre como o metapilot-native está configurado, sem mostrar tokens".
4. **Ejete o HD 1TB** com segurança e leve.

## Parte 1: programas básicos no Mac novo

1. Abra o Terminal e rode `xcode-select --install` (ferramentas da Apple; traz git e python3).
2. Instale o Homebrew (siga o site brew.sh) e depois:
   ```
   brew install gh node uv ffmpeg
   ```
3. Instale o app **Claude** e o **Claude Code**. Entre com a **MESMA conta** de sempre: os conectores (Gmail, Agenda, Drive, Docs etc.) e as skills de documentos voltam sozinhos.
   No Terminal, rode também `claude auth login` (o botão "Fazer pedido" do escritório 3D usa esse login).
4. GitHub: `gh auth login` (conta dona, GitHub.com, HTTPS, entrar pelo navegador).

## Parte 2: instalar a Agência

1. **Conecte o HD 1TB.** A pasta da Agência mora nele, junto com os vídeos e sons.
2. Baixe o pacote:
   ```
   mkdir -p ~/Projetos
   gh repo clone marcusvaz35/agencia-ia-dream-dono ~/Projetos/agencia-ia-dream-dono
   ```
3. Veja antes o que ele vai fazer (não grava nada):
   ```
   bash ~/Projetos/agencia-ia-dream-dono/instalar-tudo.sh --sim
   ```
4. Instale:
   ```
   bash ~/Projetos/agencia-ia-dream-dono/instalar-tudo.sh
   ```
   - Ele pergunta onde fica a pasta da Agência: aperte **Enter** para `/Volumes/HD 1TB/Agencia IA Dream`.
   - No final ele oferece o **EDIT IA PRO**: responda **s** (leva de 15 a 25 minutos). Para fazer depois: `bash ~/Projetos/agencia-ia-dream-dono/instalar-dono.sh --com-editpro`.

O que o instalador faz (e pode rodar de novo quantas vezes quiser):
- copia para a pasta da Agência só os arquivos que **faltam** (no HD de sempre, quase tudo já está lá);
- copia as skills, o `CLAUDE.md` global, a memória do projeto, o cofre do Obsidian (`~/Documents/Dream`) e o motor do cérebro (`~/.segundo-cerebro`);
- junta os ganchos do cérebro ao `~/.claude/settings.json`, com backup e sem duplicar;
- se o seu usuário do Mac ou a pasta da Agência forem diferentes, ele ajusta os caminhos sozinho;
- **nunca apaga nem troca** um arquivo que já existe. Se já houver um `CLAUDE.md` global diferente, ele guarda o da Agência ao lado, como `CLAUDE.md.da-agencia`.

## Parte 3: o que é manual (marque cada item)

- [ ] **segredos.env**: mova o arquivo do AirDrop para `~/.maquina-4h/segredos.env` e rode `chmod 600 ~/.maquina-4h/segredos.env`.
- [ ] **Claude**: entrou com a mesma conta? Confira em Configurações > Conectores se os conectores voltaram.
- [ ] **GitHub**: `gh auth login` feito.
- [ ] **Chrome**: instale o Chrome e a extensão **Claude in Chrome**. Entre de novo no Instagram, no ManyChat e no Magnific.
      O perfil do Chrome dos agentes (`~/.maquina-4h/chrome-agentes`) **não** vai pelo pacote, porque guarda logins. Entre de novo nele.
- [ ] **MCP do Edits** (`metapilot-native`): instale e abra o app Edits e refaça a conexão no Claude, como você anotou na Parte 0. Sem ele, o editor de podcast para e avisa.
- [ ] **Topaz Video AI**: instale e entre na conta. Confira quantos computadores a licença permite. Ele só roda quando você pede.
- [ ] **WhatsApp**: instale o WhatsApp Desktop e entre na conta (os avisos automáticos usam).
- [ ] **Permissões do Mac** (Ajustes do Sistema > Privacidade e Segurança):
      - Acessibilidade e Automação para o Terminal e o Claude (WhatsApp automático e uso do computador);
      - Gravação de Tela para o Claude (uso do computador);
      - Acesso Total ao Disco (ou "volumes removíveis") para o Terminal e o Claude, para lerem o HD.
- [ ] **Sons de interface do Real SFX**: `npm install uisfx --prefix ~/.claude/skills/real-sfx/vendor`
- [ ] **Codex** (opcional): é o curador do cérebro. Sem ele, o cérebro usa o próprio Claude.
- [ ] **Blender** (só se for mexer nos bonecos 3D do escritório).
- [ ] **MiroFish (Oráculo)**: o programa e a chave dele estão no HD (`ferramentas/mirofish/repo`). Falta recriar o ambiente Python dele (`~/.maquina-4h/mirofish-venv`). Peça ao desenvolvedor quando for usar.
- [ ] **Tarefas agendadas**: as instruções estão em `claude-global/tarefas-agendadas/`.
      **Não ligue as mesmas tarefas nos dois Macs ao mesmo tempo** (postaria e avisaria em dobro).
      Quando o Mac novo virar o principal, desligue no antigo e peça ao Claude no novo: "recrie as tarefas agendadas a partir de ~/Projetos/agencia-ia-dream-dono/claude-global/tarefas-agendadas".

## Parte 4: vídeos e sons (vão pelo HD 1TB, não pelo GitHub)

Ficam só no HD:
- `VIDEOS-PRONTOS/` e toda a mídia de `entregas/` (vídeos, áudios, imagens, renders e as pastas de trabalho `_CLAUDE`);
- `clientes/*/videos-brutos/` e os vídeos de `clientes/marcus/`;
- `conhecimento/referencias-video/` (vídeos de referência);
- `ferramentas/sfx-ceo/wav/` (os sons do CEO, 64 MB) e `ferramentas/palestra/sons/`;
- escritório 3D: arquivos de trabalho dos modelos (`modelos/3d-folhas/*/trabalho` etc.), prints de comparação e pedidos;
- MiroFish (`ferramentas/mirofish/repo`).

Se um dia a Agência ficar em outra pasta (fora do HD), copie esses itens do HD à mão.

## Parte 5: testar (5 minutos)

1. Abra uma conversa **nova** no Claude Code dentro da pasta da Agência:
   ```
   cd "/Volumes/HD 1TB/Agencia IA Dream" && claude
   ```
   Pergunte "quem são os agentes da Agência?". Ele deve listar a equipe.
2. O cérebro está ligado se aparecerem notas com 🧠 na resposta.
3. Escritório 3D: `node escritorio/servidor.mjs` e abra http://localhost:5173
4. EDIT IA PRO: "edita o vídeo de teste que está na pasta teste" (dentro do pacote).

## Atualizar depois (1 comando de cada lado)

- No Mac onde você trabalhou:
  ```
  bash "/Volumes/HD 1TB/Agencia IA Dream/ferramentas/sincronizar-github.sh" --commit
  ```
  Ele acha o pacote sozinho (`~/Projetos/edit-ia-pro-pessoal` no Mac antigo, `~/Projetos/agencia-ia-dream-dono` no novo).
  Depois da revisão do `dev-seguranca` e do seu OK: `git -C <pasta do pacote> push`.
- No outro Mac:
  ```
  cd ~/Projetos/agencia-ia-dream-dono && git pull && bash instalar-tudo.sh
  ```
  O instalador só **acrescenta**. Um arquivo que já existe não é trocado. Para trocar um arquivo, apague-o e rode de novo.

## Segurança

- O repositório privado `agencia-ia-dream-dono` continua PRIVADO: ele tem a licença do EDIT IA PRO e as conversas dos leads. A cópia pública `agencia-ia-dream-publico` não tem essas duas coisas.
- Senha, token e login **nunca** entram no pacote. O sincronizador troca o que achar por `[REMOVIDO-…]` e não faz o commit se sobrar algum achado.
- Telefones de WhatsApp encontrados em textos viram `[TELEFONE-REMOVIDO]` no pacote. O original continua no HD.
