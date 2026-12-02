# Anúncios Cheirin Bão (IMG_3281) — 5 versões para venda de franquia

Bruto: `IMG_3281.MOV` (iPhone, HDR HLG, 5:10) convertido para SDR bt709 com `avconvert` em `brutos/IMG_3281-sdr.mp4` (o original não foi tocado).

## Trocar o texto do cartão final (CTA)
1. Abra `montagem/cta.json` e troque `titulo` e/ou `botao` da versão.
2. Rode, para a versão trocada (ex.: v3):
   ```
   cd "<esta pasta>/montagem"
   uv run --directory ~/.claude/skills/editor-video python "$PWD/montar.py" v3 html
   uv run --directory ~/.claude/skills/editor-video python "$PWD/montar.py" v3 sfx
   ./produzir.sh v3 anuncio-v3-gancho-curiosidade
   ```
   (renderiza de novo, mixa, passa no portão e gera a prévia leve; ~6 min por versão)

## Onde está cada coisa
- Vídeos finais: `anuncio-v1-gancho-dor.mp4` … `anuncio-v5-gancho-frase-forte.mp4` (1080x1920, 30 fps, bt709, −14 LUFS).
- Prévias leves (< 10 MB): `leves/`.
- Folhas de quadros: `folhas/`.
- Corte de cada versão (EDIT IA PRO): `vN/edit/` (`edl_manual.json` = falas escolhidas, na ordem). As falas de todas as versões estão em `montagem/cortes.py`.
- Montagem: `montagem/montar.py` (câmera viva, gancho, legendas, faixas de papel, cenas de dados no estilo editorial, cartão CTA, efeitos, mixagem). Projeto HyperFrames de cada versão: `vN/hf/`.

## Créditos e direitos de uso
| Material | Fonte | Licença | Crédito obrigatório? |
|---|---|---|---|
| Trilha "Inspired" | Kevin MacLeod, incompetech.com | CC BY 4.0 | **Sim**: "Música: "Inspired", Kevin MacLeod (incompetech.com), CC BY 4.0 — creativecommons.org/licenses/by/4.0/". Em anúncio pago, pôr no texto do anúncio ou trocar por trilha licenciada sem atribuição. |
| Xícara de café (cartão "CAFEZINHO") | Wikimedia Commons, "Coffee NCI Visuals Online", Renee Comet | Domínio público | Não |
| Logo Cheirin Bão | material da marca (`assets/logo-cheirin-bao.png`) | da marca | — |
| Efeitos sonoros (swoosh, clicks, charge, riser, cinematic boom) | pasta do CEO `/Volumes/HD 1TB/efeitos sonoros pro claud/` | **não escrita** (o "Cinematic Boom" veio de vídeo do YouTube, pelo nome) | Conferir o direito de uso antes de rodar anúncio pago |
| Fontes Anton, Playfair Display, Inter | Google Fonts | SIL OFL 1.1 | Não |
