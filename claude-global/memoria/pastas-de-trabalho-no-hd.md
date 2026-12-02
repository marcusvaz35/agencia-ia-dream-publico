---
name: pastas-de-trabalho-no-hd
description: pastas "agencia-*" ficam e são criadas em /Volumes/HD 1TB/Agencia IA Dream, nunca em ~/Movies
metadata:
  type: feedback
---

Toda pasta de trabalho do tipo `agencia-*` fica dentro de `/Volumes/HD 1TB/Agencia IA Dream/`; as novas também são criadas ali (ordem do CEO, 30/11/2026).

**Why:** o disco do Mac vive cheio e o CEO quer tudo da Agência num lugar só.
**How to apply:** nunca criar em `~/Movies`. Conferir `df -h "/Volumes/HD 1TB"` antes de trabalho grande (sobraram ~6 GB em 30/11/2026). O Edits só exporta em `~/Movies`: copiar para o HD e tirar do Mac.
