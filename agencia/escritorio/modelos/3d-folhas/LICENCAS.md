# Licenças — personagens 3D feitos a partir das folhas (19–20/11/2026)

| O quê | De onde | Licença / condição | Situação |
|---|---|---|---|
| Aparência (cores, rosto, roupa) | Folhas do CEO em `escritorio/referencias-personagens/folhas-2026-11-19/` | Material da própria Agência | Pintado na textura por projeção (scripts em `ferramentas/3d-folhas/`) |
| FORMA 3D (malha) | Hunyuan3D-2mv (Tencent), Space grátis `tencent/Hunyuan3D-2mv` no Hugging Face, sem conta | "Tencent Hunyuan 3D 2.0 Community License". Cláusula 4.d: *"Tencent claims no rights in Outputs You generate"*. Vale fora da UE, Reino Unido e Coreia do Sul (Brasil ok). Pede licença própria só para quem tem mais de 1 milhão de usuários ativos/mês. | Usado. Fonte: https://huggingface.co/tencent/Hunyuan3D-2mv/blob/main/LICENSE (conferido em 20/11/2026) |
| Orelhas 3D e remoção do fone (v2) | Modeladas/feitas por código (`construir_orelhas`, `remover_fone.py`, OpenCV local) | Trabalho próprio; OpenCV é Apache 2.0 | Usado |
| Óculos 3D | Modelados por código (`blender_malha_textura.py`, função `construir_oculos`) | Trabalho próprio | Usado |
| Esqueleto e pesos | Gerados no Blender por script (`blender_esqueleto.py`) | Trabalho próprio. Blender é GPL, mas a licença não se aplica aos arquivos criados com ele | Usado |
| Animações (parado, andando, sentado, sentado_digitando, acenando, conversando, comemorando) | Feitas por código (`blender_animacoes.py`) | Trabalho próprio | Usado. Nenhum pacote de terceiros foi baixado |
| Nomes dos ossos | Mesmo padrão do esqueleto Quaternius/Unreal (só os nomes) | — | Permite usar depois a Universal Animation Library da Quaternius (CC0), **se o CEO autorizar o download** |
| Three.js (página de teste) | CDN jsDelivr, three@0.160.0 | MIT | Já usado no projeto |
| TRELLIS.2 (Microsoft) | Space `microsoft/TRELLIS.2` | MIT | Tentado, mas a cota grátis acabou antes de baixar o arquivo. Não usado |
