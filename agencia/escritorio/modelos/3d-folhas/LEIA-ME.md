# Personagens 3D com esqueleto e movimentos, feitos a partir das FOLHAS (grátis)

> **Regra do CEO (20/11/2026): acessórios (fone, chapéu, óculos, bolsa) só em quem tem DE VERDADE.**
> A folha pode mostrar um acessório que a pessoa não usa — o gerente-geral fica **SEM fone** por decisão do CEO.
> Para tirar um fone: `"remover": ["fone"]` em `<slug>/acessorios.json` (+ `"orelhas": {...}`), e rode `remover_fone.py`.

**GERENTE FINAL (20/11/2026, decisão do CEO) = base v2 SEM fone** + encaixe do rosto por pontos (v3) + óculos em tubo com hastes
até as ORELHAS + cabelo com mechas esculpidas e pintadas (v4: `mechas.py` + `cabelo.py`). Arquivo: `gerente-geral/gerente-geral.glb`.
Versões guardadas: v1, v2 (sem fone), v3 (com fone), v4 (com fone + cabelo novo) = `gerente-geral-v1..v4.glb`.
Ordem dos passos do gerente final: preparar_entradas -> remover_fone -> rosto_hd -> blender_malha_textura (forma da v1 +
"fone_malha": true) -> rosto_retrato -> cabelo -> blender_esqueleto -> blender_animacoes -> JPGs das expressões.

Histórico — Teste com o **gerente-geral**. **v3 (20/11/2026)**: `gerente-geral/gerente-geral.glb` (~2,3 MB: malha de ~43 mil
triângulos + textura 2048 px (cabeça com 2,3x mais pixels) + óculos em tubo + 23 ossos + 7 animações), **com fone** e "M"
nítido (decalque vetorial). Rosto do retrato grande encaixado no relevo por pontos (nariz, queixo, maçãs, mandíbula).
Expressões (troca da textura): `gerente-geral-rosto-neutro.jpg` (padrão) e `gerente-geral-rosto-sorrindo.jpg`.
Versões anteriores: `gerente-geral-v1.glb` (1ª), `gerente-geral-v2.glb` (sem fone — o CEO preferiu com fone). Página de teste (seletor v1/v2/v3):
http://localhost:5173/teste-3d-gerente.html (servidor do escritório ligado: `node escritorio/servidor.mjs`).

Tudo grátis: Hugging Face sem conta (cota diária de GPU), Blender (instalado com `brew install --cask blender`),
Python local (`uv`), OpenCV local. Nada pago, nenhuma conta criada.

## Passo a passo (repetir para cada personagem — troque `SLUG`)

Preparação (uma vez): `uv venv ~/.venvs/3d-folhas --python 3.12 && uv pip install --python ~/.venvs/3d-folhas/bin/python gradio_client pillow numpy trimesh scipy opencv-python-headless`

0. **Recortes da folha** já existem em `escritorio/personagens/SLUG/` (frente, tres_quartos, perfil, costas, tres_quartos_costas, rosto_neutro…).
1. **Entradas** (1024 px, fundo transparente):
   `~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/preparar_entradas.py SLUG`
2. **Forma 3D** no Hugging Face (Hunyuan3D-2mv, 4 vistas; gasta ~13 s da cota grátis de GPU):
   `~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/gerar_3d.py SLUG hunyuan2mv 1`
   → `SLUG/opcoes/hunyuan2mv-s1.glb`. Se a cota acabar, o erro diz em quantas horas libera (não crie conta).
3. **Óculos?** (v3: `"estilo": "tubo"` = curva com bisel redondo, cantos arredondados, apoiada no nariz). Se o personagem usa óculos, meça as lentes na imagem `entradas/frente_hd.png` (ver
   `gerente-geral/acessorios.json` como modelo) — os óculos pintados são apagados e viram óculos 3D. Sem óculos: não crie o bloco.
   No retrato grande, meça os aros como polígonos (`oculos_retrato`), porque a cor sozinha não pega as partes iluminadas.
3b. **Tirar acessório que a pessoa não usa** (ex.: fone): `~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/remover_fone.py SLUG`
   → apaga o fone (e os óculos pintados) de todas as vistas e closes, refaz o contorno da cabeça; confira `entradas/sem-fone-conferir-*.png`.
   Na malha (passo 5) as conchas e o arco são "desinflados" até a superfície da cabeça, a malha é refeita por voxels de 3 mm e
   ganha orelhas modeladas (`fone_malha: true`). Gerar a forma de novo SEM fone no Hunyuan foi testado e saiu pior (rosto achatado).
4. **Rosto em alta** (encaixa o close "rosto_neutro" da folha na vista de frente e apaga os óculos pintados):
   `~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/rosto_hd.py SLUG` → confira `entradas/frente_hd-conferir.png`.
5. **Malha + textura** (Blender sem tela, ~4 min):
   `blender -b --python ferramentas/3d-folhas/blender_malha_textura.py -- SLUG escritorio/modelos/3d-folhas/SLUG/opcoes/hunyuan2mv-s1.glb 40000 2048`
   (para só repintar depois de mexer em entradas/acessórios: `... -- SLUG --so-textura`)
4b. **"M" do fone (se tiver fone)**: `~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/decal_m.py SLUG` → `entradas/decal_fone.png`
   (letra vetorial amarelo-dourada; o passo 5 apaga o "M" borrado da projeção e aplica o decalque na face de fora das conchas).
4c. **Pontos de encaixe** (rosto no relevo): depois de um 1º passo 5, abra `trabalho/SLUG-geo-frente.png` (relevo no mesmo
   enquadramento da folha) e marque em `acessorios.json` → `marcos_frente` os pares malha/folha (ponta do nariz, queixo, maçãs,
   cantos da mandíbula) + âncoras fixas; rode o passo 5 de novo (`--so-textura`). Tira o "nariz duplo" e põe barba/boca no relevo.
5b. **Rosto pelo retrato grande + expressões** (~20 s): `~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/rosto_retrato.py SLUG`
   → alinha o retrato ao rosto 3D (ângulo, inclinação, olhos/nariz/boca; várias escalas de partida), usa o lado de perto do retrato
   e o ESPELHO dele no lado de longe (o lado de longe do retrato vem esticado); olhos, sobrancelhas e região entre as lentes vêm
   do close de frente limpo; o fone do retrato não entra (só o rosto, |x| < 10,5 cm); gera `trabalho/SLUG-textura-neutro.png` (padrão) e
   `-sorrindo.png`. Expressões cujo encaixe dá nota < 0,6 são descartadas (no gerente: "pensando" — mão no queixo — e "rindo").
   A cabeça ganha 2,3x mais pixels de textura (ilhas de UV da cabeça ampliadas no passo 5).
6. **Esqueleto + pesos** (~15 s): `blender -b --python ferramentas/3d-folhas/blender_esqueleto.py -- SLUG`
   Confira as juntas: `blender -b --python ferramentas/3d-folhas/blender_previa.py -- escritorio/modelos/3d-folhas/SLUG/trabalho/SLUG-estatico.glb escritorio/modelos/3d-folhas/SLUG/trabalho/previa.png`
   e `~/.venvs/3d-folhas/bin/python ferramentas/3d-folhas/desenhar_juntas.py SLUG escritorio/modelos/3d-folhas/SLUG/trabalho/previa.png escritorio/modelos/3d-folhas/SLUG/trabalho/juntas.png`.
   (`blender_previa.py ... rosto` faz o close do rosto; `... cinza` mostra só a forma.)
   Junta fora do lugar? Escreva `SLUG/juntas.json` com `{"cotovelo_l": [x, y, z]}` e rode de novo.
7. **Animações + GLB final** (~15 s): `blender -b --python ferramentas/3d-folhas/blender_animacoes.py -- SLUG --conferir`
   → `SLUG/SLUG.glb` e a folha de conferência `SLUG/trabalho/SLUG-poses.png`.
8. Abra a página de teste (troque `URL_GLB` e a imagem da folha) e confira de frente, 3/4, perfil, costas e rosto.

## Como funciona (resumo)
- **Forma**: Hunyuan3D-2mv recebe frente, costas e os dois lados e devolve a malha (ficou a mais fiel; TRELLIS e
  TRELLIS.2 pedem 120 s de GPU por chamada e a cota grátis sem conta não deixa).
- **Textura**: cada pixel da textura recebe a cor da folha projetando as 6 vistas (frente, costas, 2 lados, 2 em 3/4;
  ângulo das 3/4 achado pela silhueta), com teste de visibilidade, alinhamento linha a linha da silhueta (mão com mão,
  paletó com paletó), alinhamento fino da cabeça, votação entre vistas, regra "pele x roupa" e preenchimento dos pontos que
  nenhuma vista mostra com a cor vizinha mais parecida.
- **Esqueleto**: medido fatiando a malha (axila, punho, virilha, joelho, tornozelo, pescoço). Nomes dos ossos no padrão
  Quaternius/Unreal (`pelvis`, `spine_01..03`, `neck_01`, `Head`, `clavicle_l`, `upperarm_l`, `lowerarm_l`, `hand_l`,
  `thigh_l`, `calf_l`, `foot_l`, `ball_l` + `_r`). Pesos automáticos do Blender; óculos 100% na cabeça.
- **Movimentos**: feitos por código (curvas de marcha por fase: quadril, joelho, pé, balanço e giro da bacia,
  contra-giro do tronco, braços em oposição; respiração; digitação; aceno; gestos de conversa; comemoração).

## No escritório (APLICADO em 20/11/2026, OK do CEO: "aplique tudo no ambiente 3d com movimentos e tudo")
- Padrão do escritório (http://localhost:5173): os 9 em 3D, motor `escritorio/personagens-3d.js` (mesma API do
  `personagens-folhas.js`). Sentado na cadeira quando parado; `sentado_digitando` com notebook no colo quando trabalhando;
  levanta e comemora ~6,5 s (rosto sorrindo) ao concluir; `andando` com passos na velocidade REAL (parado se bater numa parede);
  acenando/conversando nos encontros. Etiqueta (nome, anel, balão) logo acima da cabeça em qualquer pose.
- Voltar aos sprites das folhas: `?bonecos=folhas`. Quem não estiver em `prontos.json` cai sozinho no sprite.
- Backups de antes da troca: `escritorio/antigo/*-antes-3d-folhas.*`. Prints: `escritorio/comparacao/escritorio-3d-folhas-*.png`.

## Para usar no escritório — dados técnicos
- No Three.js o personagem olha para **+Z**, pés em y = 0, altura 1,82 m. Clipes: `parado`, `andando`, `sentado`,
  `sentado_digitando`, `acenando`, `conversando`, `comemorando` (todos em laço, no lugar).
- `andando` foi feito para ~1,2 m/s: se o boneco anda a `v` m/s, use `acao.timeScale = v / 1.2`.
- `sentado*`: a parte de baixo da coxa fica a 0,49 m (igual a `alturaAssento` do escritório) com a origem embaixo do quadril.

## Os outros 8 personagens — receita atual (20/11/2026, tudo LOCAL e grátis)
A forma 3D sai no próprio Mac (Hunyuan3D-2mv local, sem Hugging Face/cota/token), ~12–15 min por personagem no M5:
`PYTORCH_ENABLE_MPS_FALLBACK=1 ~/.venvs/hunyuan3d/bin/python -I ferramentas/3d-folhas/gerar_3d_local.py <slug>` → `<slug>/opcoes/local2mv-s1.glb`.
**Rode UM gerador por vez e nada pesado junto** (16 GB: com outro processo grande o gerador trava em swap — aconteceu em 20/11).

Passos por personagem:
1. `preparar_entradas.py <slug>` (vistas 1024 px) e `rosto_hd.py <slug>` (close do rosto encaixado na frente; nota < 0,5 = fica a frente
   da folha; `"close_frente": false` no acessorios.json desliga, ex.: close piscando da web-designer).
2. Óculos (só quem usa na folha): `grade_oculos.py <slug> <saida.png>` e medir as lentes em `<slug>/acessorios.json` (`"estilo": "tubo"`,
   raio do tubo pela espessura do aro). Fone com letra (ex.: "W" do 01): bloco `"fone"` + `decal_m.py <slug>`.
3. `bash ferramentas/3d-folhas/pipeline.sh <slug>` = malha+textura → rosto pelo retrato (aceito só com nota ≥ 0,7, `NOTA_RETRATO`)
   → esqueleto → 7 animações → JPGs das expressões → prévia com juntas (`trabalho/juntas.png`). Log: `trabalho/pipeline.log`.
4. Conferir `trabalho/juntas.png` e `trabalho/<slug>-poses.png`; prints na página `teste-3d.html?p=<slug>` (no console:
   `await capturar('3d-<slug>')`, com o receptor local de prints ligado) e `comparar.py <slug>`.
5. **Encaixe do rosto (o que mais melhora a cara):** `marcos.py <slug> <saida.png>` mostra lado a lado o desenho e o RELEVO da malha
   com a mesma grade; marque em `acessorios.json` → `marcos_frente` os pares malha→folha (olhos, ponta do nariz, bigode/boca, queixo,
   sobrancelhas) + 8 âncoras fixas em volta; depois `blender_malha_textura.py <slug> --so-textura`, `rosto_retrato.py`,
   `blender_esqueleto.py`, `blender_animacoes.py`.

Vários de uma vez: `bash ferramentas/3d-folhas/lote.sh slug1 slug2 ...` (forma + pipeline, UM por vez; log `lote.log`).
Criar o arquivo `escritorio/modelos/3d-folhas/lote.pausa` faz o lote esperar antes do próximo (para refinar sem disputar memória).
`prontos.json` lista os personagens prontos (a página `teste-3d.html` usa).
Boné/chapéu com aba: ligue `"detectar_abas": true` no acessorios.json (palestras e ganchos) — a ABA que a forma 3D põe na frente
do rosto deixa de tapar o rosto e ganha a cor da copa. Desligado por padrão (em cachos/franja a detecção errava).
Refazer depois de mexer em marcos/acessórios: `bash ferramentas/3d-folhas/refazer.sh <slug>` (textura → rosto → esqueleto →
animações → JPGs → `trabalho/rosto.png`, ~1 min, um Blender por vez).
Mãos no esqueleto (braço encostado): a mão é a mancha de pele grande mais BAIXA de cada lado (listras bege e respingos não contam).
Fone com letra (01): a zona do fone pode ser medida na própria malha (`"relativa_a_altura": false`), como no especialista-instagram.

## Estado final (20/11/2026, 14:40) — os 9 prontos
gerente-geral (final, sem fone), social-media, editor-viral-podcast, editor-de-palestras, editor-de-video, web-designer,
especialista-ganchos, especialista-frases, especialista-instagram. Todos com 23 ossos e 7 animações, ~40–43 mil triângulos,
2,3–3,0 MB. Prints: `escritorio/comparacao/3d-<slug>-comparacao.png` e `-cabeca-comparacao.png`. Página: `teste-3d.html`.

Generalizações feitas para os outros (20/11): faixa do rosto medida pela PELE da vista de frente (testa, queixo, largura);
esqueleto escala com a altura; braço encostado no corpo / saia = plano B (mãos achadas pela pele da folha, quadril pela proporção);
região dos óculos pintada só pela frente limpa (sem "óculos fantasma"); zona do fone e decalque escalam com a altura.

## Limites conhecidos (v3)
- Cabelo mais escuro e com menos mechas que a folha; algumas manchas claras no alto da cabeça e na gola/pescoço.
- O desenho do rosto vem de imagens 2D: de perfil ficam algumas pintinhas escuras na bochecha (resto dos óculos pintados da vista de lado).
- Cota grátis do Hugging Face sem conta: além do tempo de GPU, há um **limite de execuções por dia** (no dia 20/11 acabou
  depois de 4 chamadas). Para 8 personagens, contar com 2 a 3 dias, ou o CEO decide se usa um token grátis da conta dele.
- Expressões: só "neutro" (retrato) e "sorrindo" ficaram naturais; "pensando" e "rindo" da folha não encaixam (mão no rosto, cabeça
  jogada para trás). Mão sem dedos separados (um osso por mão) — não feito nesta rodada.
- Detalhe do rosto limitado pela folha (o rosto inteiro tem ~70 px na vista de frente; o close ajuda).
- Sem dedos: a mão é um osso só (digitar = a mão inteira bate).
- O lado direito do rosto/corpo vem do espelho do perfil esquerdo (a folha só tem um perfil).
- Pontos que nenhuma vista mostra (axila, entre as pernas, topo da cabeça) são completados pela vizinhança.


## Refino de rostos (20/11/2026, tarde) — ferramentas novas
- `mascara_rosto.py <slug>`: máscara do rosto na frente (pele da testa ao queixo); o ROSTO 3D passa a ser pintado SÓ pela vista de
  frente (as vistas 3/4 e de lado, mal alinhadas, punham cabelo/sombra na pele). Polígono manual: `"rosto_mascara": {"poligono": [...]}`.
- `cabelo_cor.py <slug>`: cor do cabelo/barba igual à da folha (amostra no retrato: `"cabelo_cor"`/`"barba_cor"` com `"amostra"`),
  tira manchas claras/escuras mantendo as mechas. Usado no especialista-frases e no especialista-instagram.
- `"marcos_malha"` (em vez de `"marcos_frente"`): DEFORMA a malha para olhos/nariz/boca esculpidos irem para o lugar do desenho.
  Funcionou no especialista-instagram e no editor-de-video; PIOROU no especialista-frases e no editor-de-palestras (voltaram para
  `"marcos_frente"`, que mexe só na textura). Testar caso a caso e comparar.
- `"inclinar_aba_graus"`: levanta a aba do boné/chapéu na malha (palestras 18°, ganchos 12°).
- `"achatar_frente": {"caixa": [...]}`: achata uma placa esculpida na frente do rosto (franja do ganchos).
- `"oculos_cabeca"`: óculos 3D apoiados no cabelo (aviador dourado do editor-de-video).
- `"lentes_desenho"` em `oculos`: onde os óculos estão no DESENHO (para apagar), quando os óculos 3D vão em outro lugar (malha).
- `refazer.sh <slug> [--malha]`; `marcos.py <slug> <saida> [dy0 dy1]` (desenho | malha sombreada | relevo); `antes_depois.py <slug>`.
- Versões de antes do refino: `<slug>/antes-refino/` e `escritorio/comparacao/3d-<slug>-antes-refino-*.png`.
