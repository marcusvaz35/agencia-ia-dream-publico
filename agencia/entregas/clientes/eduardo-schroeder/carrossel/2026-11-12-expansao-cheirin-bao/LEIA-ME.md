# Carrossel Cheirin Bão — "A próxima grande expansão" (6 slides, 1080x1350)

## Arquivos
- `template/carrossel.html` — os 6 slides (`?s=3` mostra só o 3; `&tema=vermelho` força o tema).
- `template/config.js` — **tema (1 linha)**, todas as cores dos 2 temas e os textos das chamadas.
- `template/fotos.js` — foto de cada slide, corte (`pos`, `zoom`, `dy`) e escurecimento (`escuro`).
- `fotos/` — fotos reais. `previa/cafe/` e `previa/vermelho/` — PNGs dos 2 temas.
- `referencia/` — capturas e análise do post da V4.

## Gerar PNGs
`./render.sh vermelho` ou `./render.sh cafe` (prévia em `previa/<tema>/`). Versão final: `./render.sh vermelho final` (sai em `final/vermelho/`).
Trocar o tema padrão: em `config.js`, `tema: "cafe"` ou `"vermelho"`.

## Fotos usadas (mapeamento atual)
1 capa = foto3 (máquina inteira) · 2 = foto1 (mão + copo) · 3 = foto6 (tela com os cafés) · 4 = detalhe da foto3 (lateral Ouro Preto + logo frontal) · 5 = foto4 (vapor) · 6 fundo = foto4 escurecida.
Fora: foto2 (dois homens, confirmar quem são) e foto5 (outra máquina). Tema padrão agora: vermelho.

## Textos que NÃO estão no textos.md (CEO precisa aprovar; editar em `config.js`, `""` remove)
- Barra slide 2: "Veja a novidade" · slide 3: "Veja a oportunidade" · slide 4: "Veja a visão comercial" · slide 5: "Veja o fechamento"
- Slide 6: "Comente aqui" (elemento de design da referência)
- Assinatura "@schroedereduardo" no topo (como a logo da referência).
Todo o resto é o texto exato do `textos.md`; só mudei a hierarquia (no slide 2 a 1ª frase virou o título em negrito e a pergunta virou texto corrido com "loja inteira" em caixa de destaque).

## Cores
Tudo em `config.js` (`TEMAS`). "vermelho" = padrão (como a referência). "cafe" = alternativo (marrom/âmbar).
