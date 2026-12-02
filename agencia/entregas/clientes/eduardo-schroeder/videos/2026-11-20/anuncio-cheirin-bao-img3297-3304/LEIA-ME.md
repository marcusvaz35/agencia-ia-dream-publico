# Anúncios Cheirin Bão — porta-voz 2 (IMG_3297, 3298, 3300, 3301, 3304) — 5 versões para venda de franquia

Brutos: iPhone HDR HLG convertidos para SDR bt709 com `avconvert` em `brutos/*-sdr.mp4` (originais em Downloads, não tocados).
Identidade visual própria ("café e balão"), diferente dos anúncios do Eduardo (pasta `../anuncio-cheirin-bao-img3281/`). Sem Topaz (pedido do CEO).

## Trocar o texto do cartão final (CTA)
1. Abra `montagem/cta.json` e troque `titulo`, `amarelo` (palavras do título em amarelo) e/ou `botao`.
2. Rode (ex.: v3):
   ```
   cd "<esta pasta>/montagem"
   uv run --directory ~/.claude/skills/editor-video python "$PWD/montar.py" v3 html
   uv run --directory ~/.claude/skills/editor-video python "$PWD/montar.py" v3 sfx
   ./produzir.sh v3 anuncio-b-v3-gancho-verdade-dura
   ```

## Onde está cada coisa
- Finais: `anuncio-b-v1-gancho-identificacao.mp4` … `anuncio-b-v5-gancho-pergunta.mp4` (1080x1920, 30 fps, bt709, −14 LUFS). Leves: `leves/`. Folhas: `folhas/`.
- Falas de cada versão (e o que ficou de fora): `montagem/cortes.py`. Montagem: `montagem/montar.py`.

## Créditos e direitos de uso
| Material | Fonte | Licença | Crédito obrigatório? |
|---|---|---|---|
| Trilha "Wholesome" | Kevin MacLeod, incompetech.com | CC BY 4.0 | **Sim**: "Música: "Wholesome", Kevin MacLeod (incompetech.com), CC BY 4.0 — creativecommons.org/licenses/by/4.0/" (no texto do anúncio, ou trocar por trilha licenciada sem atribuição) |
| Xícara (cenas de dados) | Wikimedia Commons, "Coffee NCI Visuals Online", Renee Comet | Domínio público | Não |
| Logo Cheirin Bão | material da marca | da marca | — |
| Efeitos (swoosh, clicks, charge, ger 2, riser, cinematic boom) | pasta do CEO `/Volumes/HD 1TB/efeitos sonoros pro claud/` | **não escrita** (o "Cinematic Boom" veio do YouTube) | Conferir antes do anúncio pago |
| Fontes Bebas Neue, Montserrat, Figtree, Anton, Playfair Display | Google Fonts / Dharma Type | SIL OFL 1.1 | Não |
| Fonte Permanent Marker | Google Fonts | Apache 2.0 | Não |
