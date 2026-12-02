---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [kit, github, instalador, seguranca]
criado: 2026-11-15
atualizado: 2026-11-15
resumo: Instalador que troca marcador de caminho nos arquivos do clone suja o repositório — avisar para não commitar; auditar com git grep antes de cada push
---
# Instalador que reescreve arquivos do próprio repositório

- O `instalar.sh` do kit troca `__PASTA_AGENCIA__` pelo caminho real em todos os textos. Quem rodar dentro do clone e fizer commit leva o próprio caminho para o histórico.
- Regra: avisar no manual ("não faça commit desta pasta; use uma cópia") e, antes de cada push do kit, rodar `git grep -n '/Users/\|/Volumes'`.
- Variável de teste (ex.: `DONO_REPO_LOCAL`) não deve ficar em script público: usar função simulada no PATH nos testes.
- Commit local ainda não enviado pode ter o autor trocado (`--reset-author` com e-mail `noreply@example.invalid`); commit já enviado não se reescreve.

Ver [[Kit da Agencia para outra pessoa]].
Projetos: [[Agencia IA Dream]]
