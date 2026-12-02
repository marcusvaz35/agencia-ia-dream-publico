---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, claude, armazenamento, mac]
criado: 2026-11-20
resumo: Dados do Claude movidos do Mac (disco quase cheio) para "/Volumes/HD 1TB/Claude Armazenamento" com links simbólicos; o resto só com o app fechado, por scripts .command
---
# Armazenamento do Claude no HD externo
- Pedido do CEO (20/11/2026): mover tudo do Claude do Mac para `/Volumes/HD 1TB/Claude Armazenamento` (disco interno com ~15–19 GB livres).
- O que ocupa: `~/.claude` (projects = conversas, skills, plugins) e `~/Library/Application Support/Claude` (vm_bundles 12 GB = VM do app, caches).
- Feito: conversas paradas → `.../claude-code/projects/<pasta>` com link no lugar (conferência de nº de arquivos + bytes antes de apagar a origem; pastas com nomes começando por "-" precisam de `./` nos comandos).
- Resto (em uso pelo app aberto): `mover-o-resto-com-o-claude-fechado.command` (recusa se o Claude estiver aberto) e `voltar-tudo-para-o-mac.command` (desfaz), na pasta do HD.
- Cuidados: depois de mover, o Claude precisa do HD conectado; HD é exFAT (sem permissões/links próprios, cria `._*`); vm_bundles no exFAT pode não funcionar — se der problema, voltar só ela.

Projetos: [[Agencia IA Dream]]
