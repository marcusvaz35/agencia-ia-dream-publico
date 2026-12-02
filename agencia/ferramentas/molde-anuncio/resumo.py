#!/usr/bin/env python3
"""Tabela de um lote: resumo.py <pasta1> <pasta2> ... (lê _CLAUDE/conferencia.json de cada criativo)."""
import json, sys
from pathlib import Path
print("| criativo | duração | tempo de máquina | portão | dados na tela | fala (whisper) | avisos |")
print("|---|---|---|---|---|---|---|")
tot = 0
for p in map(Path, sys.argv[1:]):
    f = p / "_CLAUDE/conferencia.json"
    if not f.exists():
        log = p / "_CLAUDE/molde-ultimo.log"; err = log.read_text(encoding="utf-8")[-300:].replace("\n", " ") if log.exists() else "sem log"
        print(f"| {p.name} | — | — | não rodou | — | — | {err} |"); continue
    c = json.loads(f.read_text(encoding="utf-8")); m = c.get("medidas", {}); t = c.get("tempos_s", {}).get("total", 0); tot += t
    w = c.get("whisper", {}); av = "; ".join(c.get("avisos", [])) or "—"
    print(f"| {p.name} | {m.get('duracao')} s | {t/60:.1f} min | {c.get('portao', {}).get('resultado', '—')} | "
          f"{c.get('dados_pessoais', {}).get('achados', '—')} | {w.get('igual_pct', '—')}% | {av} |")
print(f"\nSoma do tempo de máquina: {tot/60:.1f} min")
