#!/usr/bin/env bash
# Sincroniza o pacote PRIVADO da Agência IA Dream (repositório agencia-ia-dream-dono) com 1 comando.
# Refaz o espelho "só a inteligência" (agencia/, claude-global/, cerebro/) com as mesmas exclusões de sempre,
# troca qualquer segredo encontrado por [REMOVIDO-...] e mostra o relatório. NUNCA dá push.
#
# Uso (de qualquer pasta):
#   bash ferramentas/sincronizar-github.sh             refaz o espelho e varre segredos (não commita)
#   bash ferramentas/sincronizar-github.sh --sim       só mostra o que mudaria (não grava nada)
#   bash ferramentas/sincronizar-github.sh --commit    refaz, varre e faz o commit LOCAL (o push é depois da revisão)
#   bash ferramentas/sincronizar-github.sh --varrer    só varre segredos no pacote inteiro
#   bash ferramentas/sincronizar-github.sh --detalhe   igual ao normal, mas mostra o contexto dos achados (sem o valor)
# Pastas (opcional): PACOTE=<clone do repositório>  AGENCIA=<pasta da Agência>  MENSAGEM="<mensagem do commit>"
#
# Regras do que entra e do que fica de fora: veja a função regra() abaixo e o NOVO-COMPUTADOR.md do pacote.
set -euo pipefail
case "${1:-}" in -h|--help) sed -n 2,13p "$0"; exit 0 ;; esac

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
RAIZ="$(dirname "$AQUI")"
PAI="$(dirname "$RAIZ")"
# Descobre onde está rodando: na Agência (<Agência>/ferramentas), na raiz do pacote (<pacote>/ferramentas)
# ou dentro do espelho (<pacote>/agencia/ferramentas).
if [ -z "${PACOTE:-}" ]; then
  if [ -d "$RAIZ/.git" ] && [ -d "$RAIZ/agencia" ]; then PACOTE="$RAIZ"
  elif [ "$(basename "$RAIZ")" = agencia ] && [ -d "$PAI/.git" ]; then PACOTE="$PAI"
  else
    # Mac de origem: ~/Projetos/edit-ia-pro-pessoal; Mac novo (NOVO-COMPUTADOR.md): ~/Projetos/agencia-ia-dream-dono
    for c in "$HOME/Projetos/edit-ia-pro-pessoal" "$HOME/Projetos/agencia-ia-dream-dono"; do
      if [ -d "$c/.git" ]; then PACOTE="$c"; break; fi
    done
    PACOTE="${PACOTE:-$HOME/Projetos/agencia-ia-dream-dono}"
  fi
fi
if [ -z "${AGENCIA:-}" ]; then
  if [ -d "$RAIZ/.claude/agents" ] && [ -f "$RAIZ/CLAUDE.md" ] && [ ! -d "$PAI/.git" ]; then AGENCIA="$RAIZ"
  else AGENCIA="/Volumes/HD 1TB/Agencia IA Dream"; fi
fi
export PACOTE AGENCIA
command -v python3 >/dev/null || { echo "Falta o python3 (instale as ferramentas de linha de comando: xcode-select --install)."; exit 1; }
exec python3 - "$@" <<'PY'
import os, sys, re, json, math, shutil, subprocess, filecmp, datetime as dt
from pathlib import Path

ARGS = sys.argv[1:]
SIM = '--sim' in ARGS
COMMIT = '--commit' in ARGS
SO_VARRER = '--varrer' in ARGS
DETALHE = '--detalhe' in ARGS
AG = Path(os.environ['AGENCIA'])
PK = Path(os.environ['PACOTE'])
HOME = Path.home()
MB = 1024 * 1024
LIMITE_ARQUIVO = 45 * MB          # GitHub recusa acima de 100 MB e avisa acima de 50 MB: margem de segurança
LIMITE_SKILL = 20 * MB            # binários/modelos de skills acima disso: baixar de novo
LIMITE_IMAGEM = 2 * MB            # "imagens só se forem pequenas"
LIMITE_MODELO_3D = 10 * MB        # modelos 3D grandes ficam fora
LIMITE_SONS_CEO = 30 * MB         # ferramentas/sfx-ceo/wav entra só se somar menos que isso


def slug(p):
    return re.sub(r'[^A-Za-z0-9]', '-', str(p))


def h(n):
    for u in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or u == 'GB':
            return f'{n:.0f} {u}' if u == 'B' else f'{n:.1f} {u}'
        n /= 1024


def git(*a, ok=False):
    r = subprocess.run(['git', '-C', str(PK), *a], capture_output=True, text=True)
    if r.returncode != 0 and not ok:
        raise SystemExit(f'git {" ".join(a)} falhou: {r.stderr.strip()}')
    return r.stdout.strip()


# ---------------------------------------------------------------- travas de segurança
if not (PK / '.git').is_dir():
    raise SystemExit(f'O pacote não é um repositório git: {PK}')
origem = git('remote', 'get-url', 'origin', ok=True)
if 'agencia-ia-dream-dono' not in origem:
    raise SystemExit('Parei: este script só trabalha no repositório PRIVADO agencia-ia-dream-dono '
                     f'(o origin de {PK} é outro). Nada foi alterado.')
if not SO_VARRER and not (AG / 'CLAUDE.md').is_file():
    raise SystemExit(f'Não achei a Agência em "{AG}" (o HD está conectado?). Nada foi alterado.')

# ---------------------------------------------------------------- tipos de arquivo
VIDEO = {'.mp4', '.mov', '.m4v', '.webm', '.mkv', '.avi', '.mxf', '.braw', '.r3d', '.prproj', '.aep', '.drp'}
AUDIO = {'.wav', '.mp3', '.m4a', '.aac', '.flac', '.ogg', '.aif', '.aiff', '.caf', '.opus', '.wma'}
IMAGEM = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.avif', '.heic', '.tif', '.tiff', '.bmp', '.svg', '.ico'}
PESADO = {'.blend', '.blend1', '.npz', '.npy', '.pt', '.pth', '.ckpt', '.safetensors', '.h5', '.dylib', '.so',
          '.metallib', '.node', '.exe', '.dll', '.zip', '.tar', '.gz', '.tgz', '.7z', '.rar', '.dmg', '.pkg',
          '.iso', '.psd', '.psb', '.exr', '.dng'}
MODELO_3D = {'.glb', '.gltf', '.bin', '.fbx', '.obj', '.usdz'}
TEXTO_DOC = {'.md', '.txt', '.json', '.csv', '.tsv', '.yaml', '.yml', '.toml', '.srt', '.vtt'}
SO_ENTREGAS = {'.md', '.json', '.csv', '.txt'}
BINARIO = VIDEO | AUDIO | IMAGEM | PESADO | MODELO_3D | {'.ttf', '.otf', '.woff', '.woff2', '.onnx', '.pdf',
                                                         '.pyc', '.tiktoken', '.dat', '.sav', '.bz2', '.mogrt'}
DIR_FORA = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache',
            'site-packages', '.Trash', '.trash', '.Trashes', '.fseventsd', '.Spotlight-V100', '.TemporaryItems'}
SEGREDO_NOMES = {'segredos.env', '.claude.json', 'settings.local.json', '.netrc', '.npmrc', '.pypirc',
                 'cookies.txt', 'cookies.json', 'Cookies', 'auth.json', 'auth.lock'}


def tipo_midia(ext):
    if ext in VIDEO: return 'vídeo (fica no HD)'
    if ext in AUDIO: return 'áudio (fica no HD)'
    if ext in PESADO: return 'arquivo pesado de trabalho (.blend, .npz, binário, compactado)'
    return None


def fora_comum(nome, ext):
    if nome.startswith('._') or nome in ('.DS_Store', 'Thumbs.db') or nome.startswith('Icon\r'):
        return 'lixo do macOS (._*, .DS_Store)'
    if nome == '.env' or nome.endswith('.env') or (nome.startswith('.env.') and not nome.endswith(('.example', '.sample', '.modelo'))):
        return 'SEGREDO: arquivo .env'
    if nome in SEGREDO_NOMES or ext in {'.pem', '.key', '.p12', '.pfx', '.keychain'} \
            or nome.startswith(('id_rsa', 'id_ed25519', 'id_ecdsa')) or re.search(r'credential', nome, re.I):
        return 'SEGREDO: credencial, chave ou login'
    if ext in {'.log', '.pid', '.out', '.pyc', '.pyo'} or nome in ('.trava', 'auth.lock'):
        return 'log ou arquivo temporário'
    if ext == '.jsonl':
        return 'registro de eventos ou conversa (.jsonl)'
    return None


def podar(perfil, rel):
    """Pasta inteira fora? rel = caminho da pasta relativo à origem. Devolve o motivo ou None."""
    partes = rel.split('/')
    nome = partes[-1]
    if nome in DIR_FORA:
        return 'ambiente/instalação (node_modules, .venv, __pycache__, .git)'
    if perfil == 'clientes' and nome == 'videos-brutos':
        return 'vídeos brutos dos clientes (ficam no HD)'
    if perfil == 'entregas' and len(partes) >= 2 and partes[-2] == '_CLAUDE':
        return 'pasta de trabalho _CLAUDE (transcrição, cortes, molde de vídeo)'
    if perfil == 'escritorio':
        if rel in ('comparacao', 'progresso-prints', 'pedidos'):
            return 'escritório: prints de comparação e pedidos (registro do Mac)'
        if len(partes) == 4 and partes[:2] == ['modelos', '3d-folhas'] and nome in ('trabalho', 'antes-refino', 'opcoes', 'entradas'):
            return 'escritório: arquivos de trabalho dos modelos 3D'
    if perfil == 'ferramentas':
        if rel == 'mirofish/repo':
            return 'MiroFish: programa de terceiros instalado (com chave no .env); fica no HD'
        if rel == 'sfx-ceo/wav' and tamanho_pasta(AG / 'ferramentas' / rel) >= LIMITE_SONS_CEO:
            return 'sons do CEO (sfx-ceo/wav, acima de 30 MB): ficam no HD'
    if perfil == 'skills' and len(partes) == 1:
        if nome == 'editor-video':
            return 'EDIT IA PRO: já está na raiz do pacote (editor-video/) e o instalar-dono.sh instala'
        if nome == 'synced':
            return 'skills sincronizadas pela conta Claude (voltam sozinhas ao logar)'
    if perfil == 'motor' and nome == 'fila':
        return 'fila de trabalho deste Mac'
    return None


def regra(perfil, rel, nome, ext, tam):
    """Arquivo fora? Devolve o motivo ou None (entra)."""
    m = fora_comum(nome, ext)
    if m: return m
    midia = tipo_midia(ext)
    if tam > LIMITE_ARQUIVO:
        return midia or ('imagem (fica no HD)' if ext in IMAGEM else 'arquivo acima de 45 MB')
    if perfil == 'texto':
        return None if ext in TEXTO_DOC else 'não é texto'
    if perfil == 'clientes':
        return None if ext in TEXTO_DOC else (midia or ('imagem' if ext in IMAGEM else 'cliente: só texto'))
    if perfil == 'entregas':
        if ext in SO_ENTREGAS: return None
        if midia: return midia
        if ext in IMAGEM: return 'imagem (fica no HD)'
        return 'entregas: só .md, .json, .csv e .txt (html, código de render etc. ficam no HD)'
    if perfil == 'skills':
        if ext in VIDEO: return 'vídeo (fica no HD)'
        if ext in {'.dylib', '.so', '.metallib', '.node', '.exe', '.dll', '.zip', '.tar', '.gz', '.tgz', '.7z', '.dmg', '.pkg'}:
            return 'binário compilado ou compactado (reinstala)'
        if tam > LIMITE_SKILL:
            return 'skill: binário ou modelo acima de 20 MB (baixar de novo)'
        return None
    if perfil == 'cofre':
        if rel.startswith('.obsidian/workspace'):
            return 'Obsidian: janelas abertas (workspace)'
        return midia
    if perfil == 'motor':
        if nome == 'registrados.txt':
            return 'cérebro: lista de conversas já registradas neste Mac'
        return None
    # perfis com mídia controlada: geral, conhecimento, ferramentas, escritorio
    if midia: return midia
    if ext in IMAGEM and tam > LIMITE_IMAGEM:
        return 'imagem grande (acima de 2 MB): fica no HD'
    if ext in MODELO_3D and tam > LIMITE_MODELO_3D:
        return 'modelo 3D grande (acima de 10 MB): fica no HD'
    return None


_cache_tam = {}
def tamanho_pasta(p):
    p = Path(p)
    if p not in _cache_tam:
        n = t = 0
        for dp, dns, fns in os.walk(p):
            for f in fns:
                if f.startswith('._'): continue
                try: t += os.lstat(os.path.join(dp, f)).st_size; n += 1
                except OSError: pass
        _cache_tam[p] = (n, t)
    return _cache_tam[p][1]


# ---------------------------------------------------------------- segredos
def entropia(s):
    c = {}
    for ch in s: c[ch] = c.get(ch, 0) + 1
    return -sum(v / len(s) * math.log2(v / len(s)) for v in c.values())


def parece_segredo(v):
    v = v.strip('\'"`')
    if len(v) < 8: return False
    low = v.lower()
    if any(w in low for w in ('removido', 'exemplo', 'example', 'xxxx', 'seu_', 'your_', 'sua_', '<', '>', '${', '{{',
                              'process.env', 'environ', 'getenv', 'placeholder', 'changeme', 'aqui', 'none', 'null',
                              'undefined')):
        return False
    if v.startswith(('http://', 'https://', '/', '~', '$', './', '../')) or '(' in v: return False   # caminho ou código
    if re.fullmatch(r'[A-Z_]+', v) or re.fullmatch(r'[a-z_][a-z0-9_\-]*', v): return False   # nome de variável
    if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+', v): return False   # objeto.atributo
    if not (re.search(r'[A-Za-z]', v) and re.search(r'\d', v)): return False
    return entropia(v) >= (3.0 if len(v) >= 16 else 2.5)


ALTA = [  # (tipo, regex, grupo a trocar)
    ('chave sk- (OpenAI/Anthropic/OpenRouter)', re.compile(r'(?<![A-Za-z0-9])sk-(?:ant-|proj-|or-v1-|live-)?[A-Za-z0-9_\-]{20,}'), 0),
    ('chave sk_ (Stripe/ElevenLabs)', re.compile(r'(?<![A-Za-z0-9])(?:sk|rk)_(?:live_|test_)?[A-Za-z0-9]{24,}'), 0),
    ('chave Google (AIza)', re.compile(r'AIza[0-9A-Za-z_\-]{30,}'), 0),
    ('token GitHub', re.compile(r'(?<![A-Za-z0-9])(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})'), 0),
    ('token Slack (xox)', re.compile(r'(?<![A-Za-z0-9])xox[abposr]-[A-Za-z0-9\-]{10,}'), 0),
    ('token Meta (EAA)', re.compile(r'(?<![A-Za-z0-9])EAA[A-Za-z0-9]{40,}'), 0),
    ('chave AWS', re.compile(r'(?<![A-Z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}(?![A-Z0-9])'), 0),
    ('token JWT', re.compile(r'eyJ[A-Za-z0-9_\-]{10,}\.eyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}'), 0),
    ('cabeçalho Bearer', re.compile(r'(?i)\bBearer\s+([A-Za-z0-9._~+/=\-]{20,})'), 1),
    ('senha dentro de URL', re.compile(r'://[^/\s:@\'"]+:([^/\s:@\'"]{4,})@'), 1),
    ('token em URL', re.compile(r'(?i)[?&](?:access_token|token|api_key|apikey|key|mcp_token|sig)=([A-Za-z0-9._\-%]{16,})'), 1),
    ('cookie de sessão', re.compile(r'(?i)\b(?:sessionid|csrftoken|ds_user_id|sb-access-token)\s*["\']?\s*[:=]\s*["\']?([A-Za-z0-9%:_\-]{8,})'), 1),
]
ATRIB = re.compile(r'(?i)\b([A-Za-z0-9_\-]*(?:api[_-]?key|apikey|token|secret|segredo|password|passwd|senha|access[_-]?key)[A-Za-z0-9_\-]*)["\'`]?\s*[:=]\s*["\'`]?([^\s"\'`,;)}\]]{8,})')
# senha escrita em texto corrido (exemplo: a palavra senha, um rótulo, dois-pontos e o valor)
SENHA_TEXTO = re.compile(r'(?i)\b(?:senha|password|passwd)\b[^\n:=]{0,40}[:=]\s*["\'`]?([^\s"\'`,;]{6,})')


def parece_senha(v):
    v = v.strip('\'"`*')
    if len(v) < 6 or any(w in v.lower() for w in ('removido', 'exemplo', 'example', 'xxx', '<', '{', '$', 'env')):
        return False
    return bool(re.search(r'[A-Za-z]', v) and re.search(r'\d', v))
TEL = [
    ('telefone (link de WhatsApp)', re.compile(r'(?i)(?:wa\.me/|whatsapp\.com/send/?\?phone=|[?&]phone=)\+?(\d{10,15})'), 1),
    ('telefone (+55)', re.compile(r'(?<![\w.,/:+\-])\+?55[\s\-]?\(?[1-9]\d\)?[\s\-]?(?:9[\s.]?)?\d{4}[\s.\-]?\d{4}(?!\w|[.,\-]\d)'), 0),
    ('telefone (celular com DDD)', re.compile(r'(?<![\w.,/:+\-])\(?[1-9]\d\)?[\s\-]?9[\s.]?\d{4}[\s.\-]?\d{4}(?!\w|[.,\-]\d)'), 0),
]
CHAVE_PRIVADA = re.compile(r'-----BEGIN [A-Z ]*PRIVATE KEY-----')


def tel_exemplo(valor):
    d = re.sub(r'\D', '', valor)[-8:]
    return bool(re.search(r'(\d)\1{4,}', d)) or d in ('12345678', '87654321', '00000000')


def redigir(texto):
    """Troca os segredos pelo marcador. Devolve (texto_novo ou None se o arquivo inteiro deve sair, achados)."""
    achados = []
    if CHAVE_PRIVADA.search(texto):
        return None, [(1, 'chave privada (arquivo tirado)', '')]

    def contexto(t, a, b):
        return (t[max(0, a - 40):a] + '«…»' + t[b:b + 25]).replace('\n', ' ')

    def troca(t, rx, g, tipo, filtro=None, marca='[REMOVIDO]'):
        partes, pos = [], 0
        for m in rx.finditer(t):
            a, b = m.span(g)
            if filtro and not filtro(m): continue
            achados.append((t.count('\n', 0, a) + 1, tipo, contexto(t, a, b) if DETALHE else ''))
            partes.append(t[pos:a]); partes.append(marca); pos = b
        partes.append(t[pos:])
        return ''.join(partes)

    for tipo, rx, g in ALTA:
        texto = troca(texto, rx, g, tipo, marca='[REMOVIDO-SEGREDO]')
    texto = troca(texto, ATRIB, 2, 'chave/token/senha atribuído', filtro=lambda m: parece_segredo(m.group(2)),
                  marca='[REMOVIDO-SEGREDO]')
    texto = troca(texto, SENHA_TEXTO, 1, 'senha escrita em texto', filtro=lambda m: parece_senha(m.group(1)),
                  marca='[REMOVIDO-SENHA]')
    for tipo, rx, g in TEL:
        texto = troca(texto, rx, g, tipo, filtro=lambda m, g=g: not tel_exemplo(m.group(g)), marca='[TELEFONE-REMOVIDO]')
    return texto, achados


def eh_texto(dados, ext):
    if ext in BINARIO: return False
    return b'\x00' not in dados[:8192]


# ---------------------------------------------------------------- o que entra
MEMORIA = HOME / '.claude' / 'projects' / slug(AG) / 'memory'
FONTES = [  # (destino no pacote, origem, perfil)
    ('agencia/.claude/agents', AG / '.claude' / 'agents', 'texto'),
    ('agencia/.claude/commands', AG / '.claude' / 'commands', 'texto'),
    ('agencia/.claude/agentes-arquivados', AG / '.claude' / 'agentes-arquivados', 'texto'),
    ('agencia/.claude/settings.json', AG / '.claude' / 'settings.json', 'texto'),
    ('agencia/.claude/launch.json', AG / '.claude' / 'launch.json', 'texto'),
    ('agencia/CLAUDE.md', AG / 'CLAUDE.md', 'texto'),
    ('agencia/PROJETO.md', AG / 'PROJETO.md', 'texto'),
    ('agencia/docs', AG / 'docs', 'geral'),
    ('agencia/conhecimento', AG / 'conhecimento', 'conhecimento'),
    ('agencia/ferramentas', AG / 'ferramentas', 'ferramentas'),
    ('agencia/escritorio', AG / 'escritorio', 'escritorio'),
    ('agencia/clientes', AG / 'clientes', 'clientes'),
    ('agencia/entregas', AG / 'entregas', 'entregas'),
    ('claude-global/CLAUDE.md', HOME / '.claude' / 'CLAUDE.md', 'texto'),
    ('claude-global/skills', HOME / '.claude' / 'skills', 'skills'),
    ('claude-global/memoria', MEMORIA, 'texto'),
    ('claude-global/tarefas-agendadas', HOME / '.claude' / 'scheduled-tasks', 'texto'),
    ('cerebro/cofre', HOME / 'Documents' / 'Dream', 'cofre'),
    ('cerebro/motor', HOME / '.segundo-cerebro', 'motor'),
]
ESPELHOS = ('agencia', 'claude-global', 'cerebro')

esperado = {}          # caminho relativo no pacote -> bytes (texto já redigido) ou Path (binário)
fora = {}              # (área, motivo) -> [arquivos, bytes]
segredos = []          # (arquivo no pacote, linha, tipo, contexto)
tirados_segredo = []   # (arquivo de origem, tipo)


def area_de(dest):
    p = dest.split('/')
    return '/'.join(p[:2]) if p[0] in ('agencia', 'claude-global', 'cerebro') and len(p) > 1 else p[0]


def anota_fora(area, motivo, n, t):
    k = (area, motivo)
    a = fora.setdefault(k, [0, 0]); a[0] += n; a[1] += t


def considera(dest, src, perfil, rel):
    nome = src.name
    ext = src.suffix.lower()
    try:
        st = src.lstat()
    except OSError:
        return
    if src.is_symlink():
        anota_fora(area_de(dest), 'atalho (link) ignorado', 1, 0); return
    motivo = regra(perfil, rel, nome, ext, st.st_size)
    if motivo:
        if motivo.startswith('SEGREDO'):
            tirados_segredo.append((str(src), motivo))
        if not motivo.startswith('lixo do macOS'):
            anota_fora(area_de(dest), motivo, 1, st.st_size)
        return
    if ext in BINARIO:
        esperado[dest] = src; return
    dados = src.read_bytes()
    if not eh_texto(dados, ext):
        esperado[dest] = src; return
    texto = dados.decode('utf-8', errors='surrogateescape')
    novo, achados = redigir(texto)
    if novo is None:
        tirados_segredo.append((str(src), achados[0][1]))
        anota_fora(area_de(dest), 'SEGREDO: chave privada', 1, st.st_size); return
    for ln, tipo, ctx in achados:
        segredos.append((dest, ln, tipo, ctx))
    esperado[dest] = novo.encode('utf-8', errors='surrogateescape')


def coleta():
    for dest, src, perfil in FONTES:
        if not src.exists():
            print(f'  [!] não achei {src} (pulado)'); continue
        if src.is_file():
            considera(dest, src, perfil, src.name); continue
        for dp, dns, fns in os.walk(src):
            reld = os.path.relpath(dp, src).replace(os.sep, '/')
            reld = '' if reld == '.' else reld
            manter = []
            for d in sorted(dns):
                r = f'{reld}/{d}' if reld else d
                motivo = podar(perfil, r)
                if motivo:
                    n_t = tamanho_pasta(Path(dp) / d) if d not in ('.git',) else 0
                    anota_fora(area_de(dest), motivo, _cache_tam.get(Path(dp) / d, (0, 0))[0], n_t)
                elif os.path.islink(os.path.join(dp, d)):
                    anota_fora(area_de(dest), 'atalho (link) ignorado', 1, 0)
                else:
                    manter.append(d)
            dns[:] = manter
            for f in sorted(fns):
                r = f'{reld}/{f}' if reld else f
                considera(f'{dest}/{r}', Path(dp) / f, perfil, r)
    # ganchos do ~/.claude/settings.json (só a parte "hooks"; o resto é configuração deste Mac)
    s = HOME / '.claude' / 'settings.json'
    if s.is_file():
        ganchos = json.loads(s.read_text()).get('hooks', {})
        conteudo = json.dumps({'_leia': 'Só os ganchos (hooks) do ~/.claude/settings.json. O instalar-tudo.sh junta estes '
                                        'ao settings.json do computador novo, com backup e sem duplicar.',
                               'hooks': ganchos}, ensure_ascii=False, indent=2) + '\n'
        novo, achados = redigir(conteudo)
        for ln, tipo, ctx in achados: segredos.append(('claude-global/settings-ganchos.json', ln, tipo, ctx))
        esperado['claude-global/settings-ganchos.json'] = novo.encode()
    # manifesto estável (usado pelo instalador para trocar caminhos se a Agência ou a pasta pessoal mudarem)
    esperado['pacote.json'] = (json.dumps({
        'agencia_original': str(AG), 'home_original': str(HOME), 'memoria_pasta_original': slug(AG),
        'repositorio': 'agencia-ia-dream-dono (PRIVADO)'}, ensure_ascii=False, indent=2) + '\n').encode()
    # o próprio sincronizador também fica na raiz do pacote
    me = AG / 'ferramentas' / 'sincronizar-github.sh'
    if me.is_file():
        esperado['ferramentas/sincronizar-github.sh'] = me.read_bytes()


def aplica():
    novos = alterados = 0
    por_area = {}
    for dest, conteudo in sorted(esperado.items()):
        alvo = PK / dest
        area = area_de(dest)
        pa = por_area.setdefault(area, {'arquivos': 0, 'bytes': 0, 'novos': 0, 'alterados': 0, 'removidos': 0})
        tam = len(conteudo) if isinstance(conteudo, bytes) else conteudo.stat().st_size
        pa['arquivos'] += 1; pa['bytes'] += tam
        if isinstance(conteudo, bytes):
            igual = alvo.is_file() and alvo.stat().st_size == len(conteudo) and alvo.read_bytes() == conteudo
        else:
            igual = alvo.is_file() and filecmp.cmp(conteudo, alvo, shallow=False)
        if igual: continue
        if alvo.exists(): pa['alterados'] += 1
        else: pa['novos'] += 1
        if SIM: continue
        alvo.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(conteudo, bytes):
            alvo.write_bytes(conteudo); inicio = conteudo[:2]
        else:
            shutil.copyfile(conteudo, alvo)
            with open(conteudo, 'rb') as fh: inicio = fh.read(2)
        os.chmod(alvo, 0o755 if inicio == b'#!' else 0o644)
    # espelho: o que saiu da origem (ou passou a ser excluído) sai do pacote
    for raiz in ESPELHOS:
        base = PK / raiz
        if not base.is_dir(): continue
        for dp, dns, fns in os.walk(base, topdown=False):
            for f in fns:
                rel = os.path.relpath(os.path.join(dp, f), PK).replace(os.sep, '/')
                if rel not in esperado:
                    por_area.setdefault(area_de(rel), {'arquivos': 0, 'bytes': 0, 'novos': 0, 'alterados': 0, 'removidos': 0})['removidos'] += 1
                    if not SIM: os.remove(os.path.join(dp, f))
            if not SIM and dp != str(base) and not os.listdir(dp):
                os.rmdir(dp)
    return por_area


def varre_pacote_inteiro():
    """Varredura final em TUDO o que está no pacote (inclusive o que já existia, como o editor-video/)."""
    pend, grandes = [], []
    for dp, dns, fns in os.walk(PK):
        dns[:] = [d for d in dns if d != '.git']
        for f in fns:
            p = Path(dp) / f
            rel = str(p.relative_to(PK))
            try: st = p.lstat()
            except OSError: continue
            if st.st_size > 50 * MB: grandes.append((rel, st.st_size))
            m = fora_comum(f, p.suffix.lower())
            if m and m.startswith('SEGREDO'): pend.append((rel, 0, m, ''))
            if p.suffix.lower() in BINARIO or p.is_symlink(): continue
            dados = p.read_bytes()
            if not eh_texto(dados, p.suffix.lower()): continue
            _, achados = redigir(dados.decode('utf-8', errors='surrogateescape'))
            for ln, tipo, ctx in achados: pend.append((rel, ln, tipo, ctx))
    return pend, grandes


# ---------------------------------------------------------------- execução
print('== Pacote PRIVADO da Agência IA Dream (agencia-ia-dream-dono)')
print(f'   Agência: {AG}\n   Pacote:  {PK}' + ('\n   MODO SIMULAÇÃO: nada será gravado' if SIM else ''))

if not SO_VARRER:
    coleta()
    por_area = aplica()
    print('\n-- Espelho (arquivos que ficam no pacote)')
    for area, d in sorted(por_area.items()):
        print(f'   {area:28s} {d["arquivos"]:6d} arquivos  {h(d["bytes"]):>9s}   '
              f'novos {d["novos"]} · alterados {d["alterados"]} · removidos {d["removidos"]}')
    print('\n-- Ficou de fora (por motivo)')
    for (area, motivo), (n, t) in sorted(fora.items(), key=lambda x: (x[0][0], -x[1][1])):
        print(f'   {area:28s} {n:6d} arq. {h(t):>9s}  {motivo}')
    print('\n-- Segredos (o valor nunca é mostrado)')
    if tirados_segredo:
        print(f'   Arquivos que NÃO entraram por serem segredo: {len(tirados_segredo)}')
        for s, tipo in tirados_segredo: print(f'     - {s}  ({tipo})')
    if segredos:
        print(f'   Trechos trocados por [REMOVIDO-…] no espelho: {len(segredos)}')
        for dest, ln, tipo, ctx in segredos:
            print(f'     - {dest}:{ln}  ({tipo})' + (f'\n         {ctx}' if DETALHE else ''))
    if not tirados_segredo and not segredos:
        print('   Nenhum segredo encontrado no que entra.')

pend, grandes = ([], []) if SIM else varre_pacote_inteiro()
if not SIM:
    print('\n-- Varredura final no pacote inteiro (depois do espelho)')
    if pend:
        print(f'   ATENÇÃO: {len(pend)} achado(s) para revisar à mão (fora do espelho ou não redigível):')
        for rel, ln, tipo, ctx in pend:
            print(f'     - {rel}:{ln}  ({tipo})' + (f'\n         {ctx}' if DETALHE else ''))
    else:
        print('   Limpo: nenhum segredo, chave, token ou telefone no pacote.')
    print('   Arquivos acima de 50 MB: ' + (', '.join(f'{r} ({h(t)})' for r, t in grandes) if grandes else 'nenhum'))
    # um .gitignore pode esconder do git parte do espelho sem avisar (ex.: "Videos/" escondia "videos/" no Mac)
    escondidos = [l for l in git('ls-files', '--others', '--ignored', '--exclude-standard', '--', *ESPELHOS).splitlines() if l]
    if escondidos:
        print(f'   ATENÇÃO: {len(escondidos)} arquivo(s) do espelho estão sendo ignorados pelo .gitignore, ex.: '
              + ', '.join(escondidos[:5]))
        grandes = grandes + [(e, 0) for e in escondidos]
    total_n = total_t = 0
    for dp, dns, fns in os.walk(PK):
        dns[:] = [d for d in dns if d != '.git']
        for f in fns:
            total_n += 1; total_t += os.lstat(os.path.join(dp, f)).st_size
    print(f'   Tamanho do pacote (sem o .git): {h(total_t)} em {total_n} arquivos')

if COMMIT and not SIM:
    if pend or grandes:
        raise SystemExit('\nNÃO fiz o commit: resolva os achados acima e rode de novo.')
    git('add', '-A')
    if not git('status', '--porcelain'):
        print('\nNada mudou desde o último commit.'); sys.exit(0)
    msg = os.environ.get('MENSAGEM') or f'Sincroniza a inteligência da Agência e do cérebro ({dt.datetime.now():%Y-%m-%d %H:%M})'
    ident = [] if git('config', 'user.email', ok=True) else ['-c', 'user.name=Agencia IA Dream Dono', '-c', 'user.email=noreply@example.invalid']
    r = subprocess.run(['git', '-C', str(PK), *ident, 'commit', '-q', '-m', msg], capture_output=True, text=True)
    if r.returncode != 0: raise SystemExit('O commit falhou: ' + r.stderr.strip())
    print(f'\nCommit LOCAL feito: {git("rev-parse", "--short", "HEAD")}  ({msg})')
    print('Push NÃO foi feito. Depois da revisão do dev-seguranca e do OK do CEO:  git -C "' + str(PK) + '" push')
elif not SIM:
    print('\nSem commit (use --commit para gravar no git local). Push nunca é feito por este script.')
sys.exit(3 if (pend or grandes) and not SIM else 0)
PY
