---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, 3d, escritorio-3d, gratis]
criado: 2026-11-20
resumo: Pipeline grátis que transformou a folha do gerente-geral em GLB com esqueleto e 7 animações — Hunyuan3D-2mv (4 vistas) + Blender sem tela + textura projetada da folha
---
# Personagens 3D grátis a partir das folhas
- 1º teste (19–20/11/2026, gerente-geral): Hunyuan3D-2mv no Hugging Face via gradio_client (sem conta) com frente/costas/lados recortados da folha → forma fiel; ~13 s de GPU por personagem, mas cada pedido exige ~40–55 s de cota livre; TRELLIS/TRELLIS.2 recusados pela cota anônima (pedem 120 s). Opção do Hunyuan com textura deu erro no site.
- Textura: projetada das vistas da própria folha no Blender 5.3 (`blender -b`), rosto do close "neutro". Óculos da IA viraram "óculos duplo" → alisar e modelar óculos 3D novos (ainda ficaram quadradões; refinar).
- Esqueleto de 23 ossos (nomes Quaternius/Unreal) com pesos automáticos; 7 animações por código (parado, andando, sentado, sentado_digitando, acenando, conversando, comemorando). 40,7 mil triângulos, textura 2048, 2,27 MB; 60 fps com 18 juntos no Mac M5.
- Arquivos: `escritorio/modelos/3d-folhas/` (LEIA-ME, LICENCAS), scripts `ferramentas/3d-folhas/`, venv `~/.venvs/3d-folhas`, teste `escritorio/teste-3d-gerente.html`.
- Limites: rosto de perto borrado (folha tem ~70 px), expressão fixa, mão sem dedos, só perfil direito na folha (espelhado). Ver [[Personagens 2.5D das folhas do CEO no escritorio]].

Projetos: [[Agencia IA Dream]]

- v3 (20/11/2026): rosto vindo do retrato grande da folha, alinhado por pontos (nariz, queixo, maçãs, mandíbula) a um mapa de relevo da malha — acabou o "nariz duplo"; "M" do fone redesenhado em vetor como decalque; óculos em tubo arredondado. Scripts novos: `decal_m.py`, `rosto_retrato.py`, `remover_fone.py`. Cota anônima do Hugging Face também tem LIMITE DE EXECUÇÕES POR DIA (além do tempo de GPU): ~2–3 dias para 8 personagens, ou token grátis do CEO.

- Token grátis do Hugging Face (20/11/2026): o CEO cria um token "Read" e salva com `~/.venvs/3d-folhas/bin/hf auth login` (ele cola; o agente nunca vê nem imprime). O gradio_client 2.7.2 só lê `HF_TOKEN` do ambiente, então o `gerar_3d.py` deve pegar `huggingface_hub.get_token()` e passar `hf_token=` ao `Client`.

- Rodar a forma 3D no próprio Mac (proposta 20/11/2026, aguardando OK do download): Hunyuan3D-2mv pelo código `hy3dgen` com `device='mps'` (shape only; sem relato confirmado de 2mv em MPS), pesos `tencent/Hunyuan3D-2mv/hunyuan3d-dit-v2-mv` 4,93 GB fp16 + VAE `hunyuan3d-vae-v2-0` 0,43 GB; ~16 GB de memória é o mínimo indicado. Guardar venv e pesos no HD externo (interno com ~17 GB livres). Plano B: Hunyuan3D-2.1 (`demo_macos.py`, MPS) ou porta MLX `AgenticVibes/hy3dmlx-shape-v2.1`.
- Gerador local instalado (20/11/2026, OK do CEO): código `Tencent/Hunyuan3D-2` em `/Volumes/HD 1TB/AI-models/hunyuan3d/codigo`, pesos 2mv em `.../pesos/Hunyuan3D-2mv/hunyuan3d-dit-v2-mv` (4,93 GB, autossuficiente), venv `~/.venvs/hunyuan3d` (disco interno). Rodar: `PYTORCH_ENABLE_MPS_FALLBACK=1 ~/.venvs/hunyuan3d/bin/python -I ferramentas/3d-folhas/gerar_3d_local.py <slug> [semente] [passos] [octree]` → `opcoes/local2mv-s<semente>.glb`.
- Dependências que pegaram no gerador local: instalar `scikit-image` (surface_extractors) e FIXAR `transformers==4.47.1` (a 5.x renomeia as camadas do DINOv2 → "Missing key(s) ... q_proj" ao carregar o conditioner).
- 1º resultado local (20/11/2026): social-media em 635 s no Mac M5 (carregar modelo 23 s; 30 passos; octree 384), 252 mil vértices, forma muito fiel à folha. Versões que funcionam juntas: transformers 4.47.1, diffusers 0.32.2, accelerate 1.2.1, huggingface_hub 0.36.2, torch 2.15.0.
- Produção em série (20/11/2026): lote local um personagem por vez (`lote.log`, pausa com `lote.pausa`), ~17 min cada; melhorias genéricas: abas de boné/chapéu detectadas e pintadas da cor da copa, close do rosto encaixado pela pele (nota mínima 0,72, senão usa a frente da folha), plano B do esqueleto pelas mãos na pele, `marcos.py` para marcar pontos do rosto (refino manual). NUNCA rodar o gerador e o Blender ao mesmo tempo no Mac de 16 GB (travou 2x). Página de teste com todos: `escritorio/teste-3d.html` lendo `modelos/3d-folhas/prontos.json`.
- 9 de 9 prontos (20/11/2026, 14:00). `ferramentas/3d-folhas/refazer.sh <slug>` refaz textura → rosto → esqueleto → animações em ~1 min depois de mexer nos pontos ou nos acessórios. A detecção da aba agora só liga para quem tem boné ou chapéu, porque em franja e cachos ela errava. Quando o braço encosta no corpo, a mão é a mancha de pele mais baixa (listras e respingos enganavam). O retrato grande encaixa pouco (notas 0,46–0,81); o ponto fraco recorrente são rosto e cabelo, que ficam menos nítidos que a folha.
- Refino (20/11/2026, tarde): pintar o rosto SÓ pela vista de frente (`mascara_rosto.py`) foi o que mais limpou a pele. `cabelo_cor.py` deixa cabelo e barba na cor da folha. No `acessorios.json` dá para deformar a malha até o desenho (funcionou no instagram; no palestras os olhos viraram fendas e na web-designer os olhos ficaram grandes demais), levantar a aba, achatar a placa da franja e apoiar óculos na cabeça. `refazer.sh <slug> --malha`. Antes e depois com `antes_depois.py`. Limite real: a forma do gerador. Nitidez igual à folha pediria outras sementes ou escultura à mão.
