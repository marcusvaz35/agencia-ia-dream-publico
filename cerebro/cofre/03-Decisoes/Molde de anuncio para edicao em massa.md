---
tipo: decisao
projetos: [Agencia IA Dream]
tags: [edicao, molde, escala, anuncio, premiere, velocidade]
criado: 2026-11-24
atualizado: 2026-11-24
resumo: Anúncios de vídeo passam a sair de um molde (`ferramentas/molde-anuncio/`): o roteirista preenche um roteiro.json e um comando faz corte, cenas, som, versão leve, pasta editável para o Premiere e conferência
---
# Molde de anúncio para edição em massa

- CEO (24/11/2026) aprovou: "Sim, montar o molde". O motivo foi a demora: cada criativo feito do zero levou de 37 a 57 min.
- Divisão do trabalho:
  - o roteirista (`editor-viral-podcast`) escolhe as falas e as cenas em `roteiro.json`;
  - o `molde.py` faz o resto sem decisão criativa.
- Contrato: `ferramentas/molde-anuncio/ROTEIRO-FORMATO.md`. As cenas são gancho, frase, caixa, lista, numero, citacao, aviso e cta.
- Entrega por vídeo:
  - MP4 em 1080x1920;
  - versão leve;
  - `editavel/` com corte limpo, artes em camada transparente, voz e efeitos em WAV, `.srt` e XML do Premiere;
  - `_CLAUDE/conferencia.json` com o tempo de cada etapa.
- Fluxo em massa:
  1. o CEO aprova a lista de roteiros em lote;
  2. o molde renderiza;
  3. o gerente olha os quadros e confere os números.
- Meta de 10 a 15 min de máquina por vídeo (ESTIMATIVA, a medir).
- Ver [[Video feito do zero por agente e lento, a velocidade vem do molde]] e [[Agencia IA Dream]].
- 24/11/2026, 1º lote: dois roteiristas em paralelo fizeram 8 roteiros em ~24 min. Cada `roteiro.json` vem com `textos-meta.md` e `ROTEIRO-RESUMO.md` (gancho, números com tempo, riscos e dúvidas de áudio).
- **Medido em 24/11/2026:**
  - o teste no criativo 2 levou 3 min 28 s, contra 37 min do jeito antigo;
  - o lote de 8 criativos (03 a 10), dois de cada vez, levou 22 min 33 s no relógio, ~2,8 min por vídeo (de 3,9 a 8,6 min de máquina cada);
  - os 8 passaram no portão, com 0 achados no `conferir_dados`.
- **Comandos:** `ferramentas/molde-anuncio/molde.sh <pasta>`, `lote.sh <pastas…>`, `--so-som`, `--rapido`, `--so-conferencia`.
- **Pasta `editavel/`:** corte limpo, artes e legenda em .mov com alfa (QuickTime Animation, ~40 MB), voz e efeitos em WAV, .srt e XML FCP7 com faixas V1/V2/A1-A4. O XML foi conferido por script, mas não foi aberto no Premiere.
- **Consertos que o molde já faz sozinho:**
  - reenquadra a tomada que mostra letreiro da gravação na borda;
  - procura a palavra da lista nas 2 falas seguintes;
  - recupera fala baixa com +12 dB.
- **Limites:**
  - em plano aberto pega o maior rosto (`quem_x` no roteiro resolve);
  - a legenda segue a transcrição do bruto;
  - datas de contexto na tela ("valores de jan/2025") não aparecem na fala.
