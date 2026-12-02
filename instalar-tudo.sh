#!/usr/bin/env bash
# Instala TUDO da Agência IA Dream num Mac novo, a partir deste pacote (copia publica agencia-ia-dream-publico; o EDIT IA PRO fica no privado):
# agentes e conhecimento da Agência, skills, memória, ganchos, o cofre do Obsidian e o motor do segundo cérebro.
# NÃO apaga e NÃO troca nada que já exista: só acrescenta o que falta. Pode rodar quantas vezes quiser.
#
# Uso:
#   bash instalar-tudo.sh --sim                  mostra o que faria, sem gravar nada
#   bash instalar-tudo.sh                        instala (pergunta onde fica a pasta da Agência)
#   bash instalar-tudo.sh --agencia "<pasta>"    instala sem perguntar a pasta da Agência
#   bash instalar-tudo.sh --sem-editpro          não oferece o EDIT IA PRO no final
# Passo a passo completo (inclusive o que é manual): NOVO-COMPUTADOR.md
set -u
SIM=0; AGENCIA=""; SEM_EDIT=0
while [ $# -gt 0 ]; do
  case "$1" in
    --sim) SIM=1 ;;
    --agencia) shift; AGENCIA="${1:-}" ;;
    --agencia=*) AGENCIA="${1#*=}" ;;
    --sem-editpro) SEM_EDIT=1 ;;
    -h|--help) sed -n 2,11p "$0"; exit 0 ;;
    *) echo "Opção desconhecida: $1 (veja: bash instalar-tudo.sh --help)"; exit 2 ;;
  esac
  shift
done
command -v python3 >/dev/null 2>&1 || { echo "Falta o python3. Rode: xcode-select --install  (e depois este instalador de novo)"; exit 1; }
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
[ -f "$AQUI/pacote.json" ] || { echo "Não achei o pacote.json ao lado deste instalador. Rode de dentro da pasta clonada."; exit 1; }
PADRAO="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["agencia_original"])' "$AQUI/pacote.json")"
if [ -z "$AGENCIA" ]; then
  if [ -t 0 ]; then read -r -p "Onde fica a pasta da Agência? (Enter = $PADRAO) " AGENCIA; fi
  AGENCIA="${AGENCIA:-$PADRAO}"
fi
case "$AGENCIA" in "~") AGENCIA="$HOME" ;; "~/"*) AGENCIA="$HOME/${AGENCIA#\~/}" ;; esac
AGENCIA="${AGENCIA%/}"
export AQUI AGENCIA SIM

python3 - <<'PY' || exit $?
import os, re, json, shutil, subprocess, datetime as dt
from pathlib import Path

AQUI = Path(os.environ['AQUI'])
DEST_AG = Path(os.environ['AGENCIA'])
SIM = os.environ['SIM'] == '1'
HOME = Path.home()
MAN = json.loads((AQUI / 'pacote.json').read_text())
ORIG_AG, ORIG_HOME = MAN['agencia_original'], MAN['home_original']
AGORA = dt.datetime.now().strftime('%Y%m%d-%H%M%S')


def slug(p):
    return re.sub(r'[^A-Za-z0-9]', '-', str(p))


def ok(t): print(f'  [ok] {t}')
def aviso(t): print(f'  [!]  {t}')
def info(t): print(f'       {t}')


# Troca de caminhos: só quando a Agência ou a pasta pessoal são diferentes das do Mac de origem.
# Uma passada só (um caminho novo nunca é trocado de novo).
TROCAS = []
if str(DEST_AG) != ORIG_AG:
    TROCAS += [(re.escape(ORIG_AG), str(DEST_AG)), (re.escape(slug(ORIG_AG)), slug(DEST_AG))]
if str(HOME) != ORIG_HOME:
    TROCAS.append((re.escape(ORIG_HOME) + r'(?=[/"\'\s`)\]]|$)', str(HOME)))
RX_TROCA = re.compile('|'.join(f'({p})' for p, _ in TROCAS)) if TROCAS else None


def conteudo(src):
    dados = src.read_bytes()
    if not RX_TROCA or b'\x00' in dados[:8192]:
        return dados
    try:
        t = dados.decode('utf-8')
    except UnicodeDecodeError:
        return dados
    return RX_TROCA.sub(lambda m: TROCAS[m.lastindex - 1][1], t).encode('utf-8')


def lixo(nome):
    return nome.startswith('._') or nome == '.DS_Store'


def copiar(src_root, dst_root, rotulo):
    """Copia arquivo por arquivo; o que já existe fica como está."""
    n = {'novos': 0, 'iguais': 0, 'diferentes': 0}
    dif = []
    for dp, dns, fns in os.walk(src_root):
        dns[:] = [d for d in dns if not lixo(d)]
        for f in sorted(fns):
            if lixo(f): continue
            s = Path(dp) / f
            rel = s.relative_to(src_root)
            d = dst_root / rel
            dados = conteudo(s)
            if d.exists() or d.is_symlink():
                if d.is_file() and d.stat().st_size == len(dados) and d.read_bytes() == dados:
                    n['iguais'] += 1
                else:
                    n['diferentes'] += 1; dif.append(str(rel))
                continue
            n['novos'] += 1
            if not SIM:
                d.parent.mkdir(parents=True, exist_ok=True)
                d.write_bytes(dados)
                os.chmod(d, s.stat().st_mode & 0o777)
    verbo = 'copiaria' if SIM else 'copiados'
    ok(f'{rotulo}: {n["novos"]} {verbo}; {n["iguais"]} já estavam iguais; {n["diferentes"]} já existiam diferentes (mantidos)')
    for r in dif[:5]:
        info(f'mantido como estava: {r}')
    if len(dif) > 5:
        info(f'... e mais {len(dif) - 5}')
    return n


print('== Agência IA Dream: instalação no Mac novo' + ('  (SIMULAÇÃO: nada será gravado)' if SIM else ''))
print(f'   Pacote:   {AQUI}\n   Agência:  {DEST_AG}\n   Pessoal:  {HOME}')
if TROCAS:
    print('   Caminhos diferentes do Mac de origem: os arquivos copiados recebem os caminhos novos.')

# 1. Agência
print('\n1/7 Pasta da Agência (agentes, conhecimento, ferramentas, escritório 3D, clientes e entregas em texto)')
partes = DEST_AG.parts
if len(partes) > 2 and partes[1] == 'Volumes' and not Path('/Volumes', partes[2]).is_dir():
    aviso(f'O disco "{partes[2]}" não está conectado. Conecte o HD e rode de novo (ou use --agencia "<outra pasta>").')
    aviso('Pulei a pasta da Agência; o resto continua.')
else:
    if DEST_AG.is_dir() and (DEST_AG / 'CLAUDE.md').is_file():
        info('A Agência já está nesta pasta (o HD de sempre): só entra o que faltar, nada é trocado.')
    copiar(AQUI / 'agencia', DEST_AG, 'Agência')

# 2. Skills
print('\n2/7 Skills do Claude (~/.claude/skills)')
src = AQUI / 'claude-global' / 'skills'
dst = HOME / '.claude' / 'skills'
novas, ja = [], []
for item in sorted(p for p in src.iterdir() if p.is_dir() and not lixo(p.name)):
    if (dst / item.name).exists():
        ja.append(item.name); continue
    novas.append(item.name)
    if not SIM:
        for dp, dns, fns in os.walk(item):
            for f in fns:
                if lixo(f): continue
                s = Path(dp) / f
                d = dst / item.name / s.relative_to(item)
                d.parent.mkdir(parents=True, exist_ok=True)
                d.write_bytes(conteudo(s)); os.chmod(d, s.stat().st_mode & 0o777)
ok(f'{len(novas)} skill(s) {"copiaria" if SIM else "copiadas"}; {len(ja)} já existiam (não mexi)')
if novas: info('novas: ' + ', '.join(novas))
if ja: info('já existiam: ' + ', '.join(ja))
info('O EDIT IA PRO (editor-video) e as skills oficiais do HyperFrames vêm do instalar-dono.sh (passo do final).')

# 3. CLAUDE.md global
print('\n3/7 Instruções globais (~/.claude/CLAUDE.md)')
s, d = AQUI / 'claude-global' / 'CLAUDE.md', HOME / '.claude' / 'CLAUDE.md'
dados = conteudo(s)
if not d.exists():
    if not SIM: d.parent.mkdir(parents=True, exist_ok=True); d.write_bytes(dados)
    ok('copiaria' if SIM else 'copiado')
elif d.read_bytes() == dados:
    ok('já estava igual')
else:
    extra = d.with_name('CLAUDE.md.da-agencia')
    if not SIM: extra.write_bytes(dados)
    aviso(f'Já existe um CLAUDE.md diferente: mantive o seu e {"salvaria" if SIM else "salvei"} o da Agência em {extra}.')
    info('Junte os dois à mão (ou peça ao Claude para juntar).')

# 4. Memória do projeto
print('\n4/7 Memória do projeto da Agência')
mem = HOME / '.claude' / 'projects' / slug(DEST_AG) / 'memory'
info(f'pasta: {mem}')
copiar(AQUI / 'claude-global' / 'memoria', mem, 'Memória')

# 5. Cofre do Obsidian
print('\n5/7 Segundo cérebro: cofre do Obsidian (~/Documents/Dream)')
copiar(AQUI / 'cerebro' / 'cofre', HOME / 'Documents' / 'Dream', 'Cofre')

# 6. Motor do cérebro
print('\n6/7 Segundo cérebro: motor (~/.segundo-cerebro)')
motor = HOME / '.segundo-cerebro'
cfg_src, cfg_dst = AQUI / 'cerebro' / 'motor' / 'config.json', motor / 'config.json'
for s in sorted((AQUI / 'cerebro' / 'motor').iterdir()):
    if lixo(s.name) or s.name == 'config.json' or not s.is_file(): continue
    d = motor / s.name
    if d.exists():
        ok(f'{s.name}: já existia (mantido)'); continue
    if not SIM: motor.mkdir(parents=True, exist_ok=True); d.write_bytes(conteudo(s)); os.chmod(d, 0o644)
    ok(f'{s.name}: {"copiaria" if SIM else "copiado"}')
if cfg_dst.exists():
    ok('config.json: já existia (mantido)')
else:
    cfg = json.loads(conteudo(cfg_src).decode())
    cfg['vault'] = str(HOME / 'Documents' / 'Dream')
    for prog in ('claude', 'codex'):
        if prog in cfg and not Path(cfg[prog]).exists():
            achado = shutil.which(prog)
            cfg[prog] = achado or str(HOME / '.local' / 'bin' / prog)
    if not SIM:
        motor.mkdir(parents=True, exist_ok=True)
        cfg_dst.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + '\n')
    ok(f'config.json: {"criaria" if SIM else "criado"} (cofre em {cfg["vault"]})')
if not SIM: (motor / 'fila').mkdir(parents=True, exist_ok=True)

# 7. Ganchos no ~/.claude/settings.json
print('\n7/7 Ganchos do cérebro no ~/.claude/settings.json')
novo = json.loads((AQUI / 'claude-global' / 'settings-ganchos.json').read_text()).get('hooks', {})
alvo = HOME / '.claude' / 'settings.json'
try:
    atual = json.loads(alvo.read_text()) if alvo.exists() else {}
except json.JSONDecodeError:
    atual = None
    aviso('O settings.json atual não é um JSON válido: não mexi. Arrume-o e rode de novo.')
if atual is not None:
    hooks = atual.setdefault('hooks', {})
    adicionados = []
    for evento, grupos in novo.items():
        lista = hooks.setdefault(evento, [])
        existentes = {h.get('command') for g in lista for h in g.get('hooks', [])}
        for g in grupos:
            faltam = [h for h in g.get('hooks', []) if h.get('command') not in existentes]
            if faltam:
                lista.append({**{k: v for k, v in g.items() if k != 'hooks'}, 'hooks': faltam})
                existentes.update(h.get('command') for h in faltam)
                adicionados += [f'{evento}: {h.get("command")}' for h in faltam]
    if not adicionados:
        ok('os ganchos já estavam lá (nada duplicado)')
    else:
        if not SIM:
            if alvo.exists():
                backup = alvo.with_name(f'settings.json.bak-agencia-{AGORA}')
                shutil.copy2(alvo, backup)
                info(f'backup: {backup}')
            alvo.parent.mkdir(parents=True, exist_ok=True)
            alvo.write_text(json.dumps(atual, ensure_ascii=False, indent=2) + '\n')
        ok(f'{len(adicionados)} gancho(s) {"seriam juntados" if SIM else "juntados"}:')
        for a in adicionados: info(a)

# Índices do cofre
if not SIM and (motor / 'cerebro.py').is_file():
    r = subprocess.run(['python3', str(motor / 'cerebro.py'), 'indices'], capture_output=True, text=True, timeout=120)
    (ok if r.returncode == 0 else aviso)('índices do cofre refeitos' if r.returncode == 0 else
                                         'não consegui refazer os índices (rode: python3 ~/.segundo-cerebro/cerebro.py indices)')

# Conferência do que é manual
print('\n== Conferência (o que não vem pelo GitHub)')
dicas = {'claude': 'instale o Claude Code e entre com a MESMA conta', 'gh': 'brew install gh  e  gh auth login',
         'git': 'xcode-select --install', 'node': 'brew install node', 'python3': 'xcode-select --install',
         'ffmpeg': 'brew install ffmpeg (ou o instalar-dono.sh baixa)', 'uv': 'brew install uv (o EDIT IA PRO precisa)',
         'codex': 'opcional: curador do cérebro (sem ele o cérebro usa o Claude)'}
for prog, dica in dicas.items():
    (ok if shutil.which(prog) else aviso)(f'{prog}' + ('' if shutil.which(prog) else f': falta ({dica})'))
seg = HOME / '.maquina-4h' / 'segredos.env'
(ok if seg.is_file() else aviso)('segredos.env' + ('' if seg.is_file() else ': falta (traga por AirDrop para ~/.maquina-4h/segredos.env)'))
print('\nO resto (logins, Chrome, MCP do Edits, Topaz, WhatsApp, permissões do Mac): NOVO-COMPUTADOR.md')
PY

# EDIT IA PRO (opcional, demora)
if [ "$SIM" = 1 ]; then
  echo; echo "Simulação concluída. Para instalar de verdade: bash \"$AQUI/instalar-tudo.sh\""
  exit 0
fi
if [ "$SEM_EDIT" = 0 ] && [ ! -f "$AQUI/instalar-dono.sh" ]; then
  echo
  echo "  EDIT IA PRO e skills de terceiros: nao vem nesta copia publica (licenca). Instale pelo repositorio privado, logado no GitHub."
elif [ "$SEM_EDIT" = 0 ]; then
  echo
  if [ -d "$HOME/.claude/skills/editor-video/.venv" ]; then
    echo "  [ok] EDIT IA PRO já instalado"
  elif [ -t 0 ]; then
    read -r -p "Instalar o EDIT IA PRO agora? Leva de 15 a 25 minutos. [s/N] " r
    case "$r" in s|S|sim|SIM) bash "$AQUI/instalar-dono.sh" --com-editpro ;; *) echo "  Depois: bash \"$AQUI/instalar-dono.sh\" --com-editpro" ;; esac
  else
    echo "  EDIT IA PRO: quando quiser, rode  bash \"$AQUI/instalar-dono.sh\" --com-editpro  (15 a 25 min)"
  fi
fi
echo; echo "Pronto. Abra uma conversa NOVA no Claude Code dentro da pasta da Agência para os ganchos valerem."
