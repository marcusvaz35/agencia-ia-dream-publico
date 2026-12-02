# Auditoria de segurança: Real SFX (Clipwing) e Earshot (Leonxlnx)

Data: 15/11/2026 · Auditor: Dev de Segurança · Método: leitura de código e busca por padrões perigosos (nada foi instalado nem executado; clones em `/private/tmp/claude-501/-Volumes-HD-1TB-Agencia-IA-Dream/2ae8b6f0-0364-4840-a452-7fc7ed9c475d/scratchpad/auditoria-sfx/`).

## Veredito

| Ferramenta | Veredito | Resumo |
|---|---|---|
| Real SFX (commit `edbefcbc3474869e6cc1e8a7ca583b0efd0dab7e`) | SEGURO PARA INSTALAR, com condições | Código limpo. Cuidado só com `--uisfx` (npm sem versão fixa) e com os instaladores opcionais. |
| Earshot (commit `4ac3d2ac2b151e1c23376f9ce7f3047a17050013`, v0.4.1) | SEGURO PARA INSTALAR, com condições | Código limpo, sem telemetria, MCP só por stdio. Cuidado: fixar o commit, e o MCP aceita qualquer caminho de arquivo que o agente mandar. |

Nenhum achado CRÍTICO ou ALTO. Nenhum segredo, telemetria, `eval/exec/pickle/os.system/shell=True` ou `curl|sh` encontrado nas duas.

---

## 1. Real SFX

Arquivos olhados: `skills/real-sfx/SKILL.md` (498 linhas), `README.md`, `scripts/*.py` (40 scripts), `config.json`, `vendor/`.

### Achados

**[MÉDIO] `setup.py init --uisfx` roda `npm install uisfx` sem versão fixa** · `scripts/setup.py:139-144` (`subprocess.check_call([npm, "install", "uisfx", "--prefix", str(vendor), "--no-audit", "--no-fund"])`)
- Risco: baixa a versão mais recente do pacote `uisfx` no registro npm e o npm roda scripts de instalação do pacote e das dependências dele. Se o pacote for comprometido no futuro, roda código no Mac do CEO. Hoje a v0.4.0 não tem scripts de instalação nem dependências (`vendor/node_modules/uisfx/package.json`), mas a "última versão" pode mudar.
- É desnecessário: o repositório já traz `vendor/node_modules/uisfx` v0.4.0 pronto, com 12 pacotes x 78 sons = 936 mp3 (conferido: 78 em `sounds/studio`; `config.json` aponta para esse caminho e usa o pacote `studio`).
- Correção: NÃO use `--uisfx`. Use só `init --index`.
- Categoria OWASP: A03 (cadeia de suprimentos).

**[MÉDIO] Instaladores opcionais baixam pacotes e modelos grandes** · `scripts/listen.py:75-98` e `scripts/hear.py:94-121`
- `listen.py install --yes`: cria venv local na pasta da skill, `pip install onnxruntime numpy` (sem versão fixa) e baixa `yamnet.onnx` de `huggingface.co/audiomagic/yamnet-onnx` (repositório de terceiro, não do Google). Confere só o tamanho do arquivo (`MODEL_BYTES`), não o hash. Um modelo `.onnx` não executa código Python, então o risco é baixo, mas a conferência é fraca.
- `hear.py install --yes`: cerca de 3,1 GB (torch 2.11.0 fixado, modelo `mispeech/midashenglm-0.6b-fp32` em revisão fixada `3969e451...`, tamanho conferido). Usa `trust_remote_code=True` (`hear.py:138,141`), mas com mitigação boa: trava de SHA-256 dos 3 arquivos `.py` do modelo (`hear.py:50-54, 128-132`), roda offline, e se o hash não bate ele se recusa a rodar. Porém a flag `--trust-unreviewed` desliga a trava.
- Nenhum dos dois roda no comando de instalação pedido. Só são chamados se o agente os executar depois.
- Correção: não rodar `listen.py install` nem `hear.py install` sem pedir ao CEO. Nunca usar `--trust-unreviewed`.

**[BAIXO] `from_synth.py` executa script Node do projeto do usuário** · `scripts/from_synth.py:419` e `:324-338`
- Roda `node -r hook script` para capturar os sons que um script de síntese do projeto gera. O hook troca por funções vazias as gravações em disco, `child_process` etc. Isso é uma proteção parcial, não um sandbox. Só roda código que já é do próprio projeto do CEO (HyperFrames), então é o comportamento esperado.
- Correção: usar só em projetos próprios, nunca em script de terceiros.

**[BAIXO] `listen_page.py serve --lan` abre servidor HTTP na rede local (`0.0.0.0`)** · `scripts/listen_page.py:369-378`
- Padrão é `127.0.0.1` (só o próprio Mac). Com `--lan` qualquer pessoa na rede Wi-Fi acessa a página de escuta, sem senha. Há proteção contra `../` (`listen_page.py:317`) e a gravação é só em `verdicts.json`.
- Correção: não usar `--lan` em rede pública/compartilhada.

**[BAIXO] Sem arquivo LICENSE no repositório Clipwing** · `find` não achou LICENSE fora do uisfx. A licença MIT dos scripts só aparece em `README.md:106`.
- Correção: aceitável para uso interno; para redistribuir, pedir o arquivo ao autor.

### Itens verificados e limpos
- `SKILL.md` (todo): sem instrução perigosa. Não manda apagar arquivos (a única menção é `SKILL.md:454`, "oferecer para apagar" renders de rodadas, ou seja, pede ao usuário), não envia dados, não manda ignorar regras, e diz "não altere o projeto nem a pasta da skill" (`SKILL.md:18-19`, regra de trabalhar em `work/` e `result/`). Menciona "ask before calling other skills" (`references/handoff.md`).
- `scripts/setup.py` (188 linhas): sem rede própria; só `check`, `scan`, `init`, `add-library`. Escreve apenas `config.json` e `vendor/` dentro da pasta da skill e roda `build_index.py` (grava `library_index.json`). Sem `shell=True`, `eval`, `exec`, `pickle`, `os.system`.
- Todo `subprocess` usa lista de argumentos (ffmpeg, ffprobe, node, python, pip, npm); nenhum `shell=True`.
- Rede em todo o `scripts/`: apenas `listen.py` (Hugging Face, só no `install`), `hear.py` (download.pytorch.org e Hugging Face, só no `install`), `setup.py` (npm, só com `--uisfx`) e `listen_page.py` (servidor local). Sem telemetria, sem upload de arquivo do usuário.
- Sem leitura de `~/.ssh`, `~/.claude`, `~/.maquina-4h`, `~/Documents/Dream`, nem de variáveis com chaves. As variáveis lidas são só `REAL_SFX_*` (caminhos de configuração/teste) e cópia de `os.environ` para subprocessos.
- Exclusões (`unlink`/`rmtree`) só em arquivos temporários criados por ele mesmo (`work`, `_work`, `rounds`).
- Dependências: não há `requirements.txt` nem `pyproject`. Usa a biblioteca padrão do Python e depende de ffmpeg/ffprobe do sistema. `vendor/package.json` só tem `{"name":"real-sfx-vendor","private":true}`.
- Licença dos sons: `vendor/node_modules/uisfx/LICENSE-AUDIO` declara os sons como CC0 1.0; o código do pacote é MIT (autor "Yuki Capital"). Confere com o README (`README.md:34,106`). Observação: são 936 arquivos (12 pacotes de 78), não só 78.
- Histórico: 6 commits no total, todos do autor `lstparrot` (único colaborador), de 13/10 a 21/10/2026. O commit fixado `edbefcb` adiciona a skill inteira de uma vez (1002 arquivos), sem histórico de revisão incremental. Isso não é alerta por si, mas significa que não existe "histórico limpo" para comparar.

### Condições e comandos seguros (Real SFX)
1. Instalar copiando do commit fixado (não do `main`):
   ```
   git clone https://github.com/Clipwing/skills /tmp/clipwing-skills
   git -C /tmp/clipwing-skills checkout edbefcbc3474869e6cc1e8a7ca583b0efd0dab7e
   cp -R /tmp/clipwing-skills/skills/real-sfx ~/.claude/skills/real-sfx
   ```
2. Configurar SEM `--uisfx` (os sons CC0 já vêm junto):
   ```
   python3 ~/.claude/skills/real-sfx/scripts/setup.py init --index
   python3 ~/.claude/skills/real-sfx/scripts/setup.py check
   ```
   O comando original do pedido era `init --uisfx --index`; a recomendação é tirar o `--uisfx`.
3. Pré-requisito: ffmpeg e ffprobe no PATH (o README pede `ffmpeg-full` do Homebrew para os filtros `drawtext` e `rubberband`). Isso é instalação do CEO por fora; não foi verificado se já existe no Mac.
4. Não rodar `listen.py install`, `hear.py install` nem `listen_page.py serve --lan` sem pedir ao CEO.

---

## 2. Earshot

Arquivos olhados: `pyproject.toml`, `LICENSE`, `earshot/mcp_server.py`, `config.py`, `models/hub.py`, `models/clap.py`, `llm.py`, `doctor.py`, `cli.py`, `video.py`, `audio.py`, `skills/earshot/SKILL.md`, `docs/CREDITS_FIT.md`, além de busca por padrões em todo `earshot/`.

### Achados

**[MÉDIO] O servidor MCP aceita qualquer caminho do disco e algumas ferramentas gravam em qualquer caminho** · `earshot/mcp_server.py:102-110` (`_file`), `:538-541` (`_out_path`), `:566-588` (`sfx_render`), `:591-607` (`kit_render`), `:431-460` (`sheet`, `out_png`)
- Risco em linguagem simples: o agente que usa o MCP pode mandar analisar qualquer arquivo de áudio/vídeo do Mac e pode gravar WAV/PNG num caminho absoluto escolhido por ele, sobrescrevendo um arquivo existente. Não há "pasta permitida". Sem isso o servidor não faz nada sozinho: só age quando um agente chama. Instalando com `--scope user`, isso vale para todos os projetos e para todos os agentes da Agência.
- Correção: instalar com `--scope project` só no projeto que usa som (ou conferir os caminhos de saída antes de aprovar). Orientar os agentes a gravar apenas em `entregas/` ou na pasta do projeto. Aprovar manualmente as chamadas de `sfx_render`, `kit_render` e `sheet` com `out`.
- Categoria OWASP: A01 (controle de acesso).

**[MÉDIO] Instalação não fixa versão: `git+https://...` pega o último commit e as dependências usam `>=`** · `pyproject.toml:26-37`
- Risco: o comando do pedido (`uv tool install "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"`) instala o commit mais recente do repositório no dia. Se o autor (ou alguém que ganhe acesso) publicar algo ruim depois, vai para o Mac. Além disso as dependências (`numpy>=1.26`, `torch>=2.6`, `transformers>=4.40`, `mcp>=2` etc.) são pegas na última versão. Todos os nomes são de pacotes legítimos e conhecidos (numpy, scipy, soundfile, soxr, librosa, pyloudnorm, scikit-learn, pillow, matplotlib, torch, transformers, mcp, requests). Sem typosquatting. `mcp` 2.3.0 existe no PyPI (conferido). Build backend padrão `setuptools>=69`; sem hooks de instalação estranhos nem `setup.py` customizado.
- Correção: fixar o commit auditado na instalação (comando abaixo). Não há arquivo de travamento (lockfile) de dependências no repositório.
- Categoria OWASP: A03.

**[BAIXO] Modelo CLAP vem de uma revisão `refs/pr/2` (conversão automática para safetensors)** · `earshot/config.py:44-56`
- A revisão `16c8cc3159a3c8a31e8ff5ef1f66b0d9ab3667db` é o commit do bot de conversão do Hugging Face sobre o `main` do `laion/larger_clap_general`, escolhido porque o `main` só tem pesos em formato pickle (que poderia executar código). Isso é uma decisão de segurança correta do autor (safetensors não executa código), porém o commit é de PR, não do dono do modelo. Não consegui abrir o Hugging Face para conferir esse commit (ver seção "não consegui verificar").
- Não há hash do arquivo: a garantia vem do commit fixado, que o Hugging Face usa para endereçar o conteúdo.

**[BAIXO] `llm_critique` pode enviar áudio ao Google Gemini** · `earshot/llm.py:11-16, 447-466`, `mcp_server.py:500-529`
- Só funciona se existir `GEMINI_API_KEY`/`GOOGLE_API_KEY` no ambiente E `consent=true`. Sem chave ou sem consentimento, não envia nada (`llm.py:459-471`) e devolve instruções. A chave só vai no cabeçalho `x-goog-api-key` e é mascarada em erros (`_scrub`). `skills/earshot/SKILL.md:202-203` instrui o agente: "ask first, never pass consent=true on your own".
- Correção: não definir `GEMINI_API_KEY` no ambiente do MCP (não passar `-e GEMINI_API_KEY`). Assim a ferramenta fica desativada. O comando de instalação do pedido não passa a chave, então já está correto.

### Itens verificados e limpos
- `SKILL.md` do Earshot e do `real-sound`: sem instruções perigosas (nada de apagar, enviar dados ou ignorar regras). Pede consentimento antes de upload.
- Servidor MCP: transporte somente stdio (`mcp_server.py:2` "stdio transport", `srv.run('stdio')`; sem porta de rede, sem host/SSE/HTTP). 16 ferramentas: `measure, describe, match, rank, find, compare, ab, realness, timeline, sheet, critique, doctor, llm_critique, sfx_list, sfx_render, kit_render` (`mcp_server.py:550-560` e `TOOLS`). Só `llm_critique` é marcada como "fala com a internet" (`TOOLS`, `mcp_server.py` após `tool_llm_critique`). Nenhuma ferramenta executa comando arbitrário; os `subprocess` existentes chamam só `ffmpeg`/`ffprobe` com lista de argumentos (`audio.py:81,108,175`, `video.py:54,96,114`, `llm.py:261`, `gallery.py:626`).
- Sem `shell=True`, `eval`, `exec`, `os.system`, `pickle`, `trust_remote_code` em `earshot/`. `np.load` sempre com `allow_pickle=False` onde há chamada direta (`profile.py`, `clap.py:41`, `video.py:49`); os demais `np.load` simples (`vocab.py`, `timeline.py`, `ast.py`, `clap.py`) carregam arquivos `.npy` do próprio cache em `~/.cache/earshot`, e o NumPy atual recusa pickle por padrão.
- Rede: apenas (a) download de modelos do Hugging Face via `snapshot_download` com revisão fixada e lista de arquivos permitidos (`models/hub.py:199-203`), recusado se `EARSHOT_OFFLINE`/`HF_HUB_OFFLINE` estiver ligado (`config.py:68-76`); (b) Gemini, opcional, descrito acima. Sem telemetria nem analytics.
- Modelos: `laion/larger_clap_general` e `MIT/ast-finetuned-audioset-10-10-0.4593` são os nomes oficiais pedidos (`config.py:38-39`). O AST está fixado em `f826b80d28226b62986cc218e5cec390b1096902` (`main`, que já tem safetensors). Os modelos só são baixados em `earshot doctor --fetch` (776 MB de safetensors fixados; README fala em ~1,1 GB no total) ou na primeira chamada que precisa deles, para `~/.cache/earshot/hf` (`config.py:20-31`).
- Segredos: não lê `~/.ssh`, `~/.claude`, `~/.maquina-4h`, nem `~/Documents/Dream`. Variáveis lidas: `EARSHOT_*`, `HF_*`/`TRANSFORMERS_OFFLINE`, `OPENBLAS_NUM_THREADS`, `ONEDNN_MAX_CPU_ISA`, `GEMINI_API_KEY`/`GOOGLE_API_KEY` (só para o `llm_critique`, e `doctor.py:131` registra apenas se estão presentes, não o valor).
- Escrita em disco: cache em `~/.cache/earshot` (`EARSHOT_HOME`); fora disso só caminhos que o usuário/agente informa (ver achado MÉDIO acima).
- Licença: `LICENSE` MIT presente (Copyright 2026 Leon Lin). Banco de sons: as 252 sons são receitas geradas por código (nenhuma gravação é distribuída; `README.md:424` "No audio or video is stored in this repo"). 15 são "fits" medidos de gravações do Freesound, todas CC0 1.0, com autores citados em `docs/CREDITS_FIT.md`. Os modelos têm licenças próprias dos autores (`README.md:427-429`). Não conferi a licença exata de CLAP e AST (ver abaixo).
- Histórico: 51 commits; autor principal Leonxlnx/Leon Lin (42), mais 4 contribuidores externos com PRs pequenos (DarkChunk 4, Smit Machhi 2, kye 1, lunar-me 2). Li o diff dos commits externos de código (`ff41f07`, `323e743`, `5a4d844`, `9e550d6`, `2730201`, `cd83c3e`): são correções legítimas (limite de threads, tratamento de erro, checagem de NaN, glob só de arquivos, índice do uv para torch CPU `download.pytorch.org/whl/cpu`, fonte oficial). Nada estranho nos últimos 20 commits (`git log --stat -20`); o último é o release 0.4.1 de 06/11/2026.

### Condições e comandos seguros (Earshot)
1. Instalar fixando o commit auditado (em vez do comando do pedido):
   ```
   uv tool install "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot@4ac3d2ac2b151e1c23376f9ce7f3047a17050013"
   ```
2. Registrar o MCP no escopo do projeto, não do usuário, e sem a chave Gemini:
   ```
   claude mcp add earshot --scope project -- earshot mcp
   ```
   (O pedido usava `--scope user`; o escopo `project` limita aos agentes do projeto que usa som.) Não passar `-e GEMINI_API_KEY=...`.
3. Baixar os modelos só com OK do CEO (cerca de 1,1 GB, vai para `~/.cache/earshot`): `earshot doctor --fetch`. Esse comando só acessa o Hugging Face nas revisões fixadas.
4. Orientar os agentes: não usar `llm_critique`; gravar saídas só dentro de `entregas/` ou da pasta do projeto.
5. Atualizar só depois de nova revisão do diff (não rodar `uv tool upgrade` às cegas).

---

## O que NÃO consegui verificar
- Não instalei nem executei nada (de propósito); portanto não testei comportamento em tempo de execução, só li o código.
- Não abri o Hugging Face para conferir os commits dos modelos (`16c8cc3...`, `f826b80...`, `3969e451...`) nem a licença exata de CLAP e AST.
- Não li linha a linha todos os 40 scripts do Real SFX nem todos os módulos DSP do Earshot (`forge/`, `fit/`, `recipes/`), só fiz busca por padrões perigosos (execução, rede, leitura de segredos, exclusão) e li por completo `setup.py`, `listen.py`, `hear.py` (instalação), `listen_page.py` (servidor) e o MCP do Earshot. Os trechos de DSP não fazem chamadas de rede ou de sistema, segundo a busca.
- Não auditei as dependências transitivas (torch, transformers, mcp 2.3.0 etc.) nem rodei `pip-audit`. Não há `requirements`/lockfile para o Real SFX nem para o Earshot.
- Não abri o conteúdo dos `.mp3` (936 arquivos) nem os `.skill` em `packages/` do repositório Clipwing (não usados na instalação). Não conferi se o ffmpeg do Mac tem `drawtext` e `rubberband`.
- Não conferi o pacote `uisfx` publicado no npm contra a cópia do repositório (por isso a recomendação de não rodar `--uisfx`).

## Próximos passos
1. CEO aprova a instalação nas condições acima (fixar commits, sem `--uisfx`, MCP em `--scope project`).
2. O `desenvolvedor` (ou o CEO) executa os comandos seguros; nada foi instalado por este agente.
3. Em 30 dias ou antes de qualquer atualização, repetir a revisão sobre o diff entre o commit fixado e o novo.
