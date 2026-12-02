---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [aprendizado, mac, hd-externo, lixeira]
criado: 2026-12-01
atualizado: 2026-12-01
resumo: A lixeira do Mac junta a de cada disco; "zero bytes" pode esconder arquivos reais com acento decomposto que o macOS lista e não abre em exFAT (o Finder diz "em uso")
---
# Lixeira do Mac mora em cada disco

- **Onde fica:** cada disco tem a sua lixeira (HD externo: `.Trashes/501`). A interna pode estar vazia e a tela mostrar itens do HD.
- **Como olhar:** o terminal é barrado pela privacidade do macOS; usar o Finder (Obter Informações mostra disco, tamanho e itens ocultos). Não contornar por script.
- **Antes de apagar para sempre:** dizer o que será apagado, que não tem volta, e conferir a cópia por quantidade E tamanho. Em 01/12/2026 a contagem no Drive batia, mas 3 vídeos estavam com zero bytes.
- **Contar sem as sobras:** ignorar `._*` e pastas `.sb-*` (cópia interrompida), que inflam o número.
- **Ver a lixeira COMPLETA antes de listar:** abrir a pasta `.Trashes` de um disco mostra só aquele disco; abrir a lixeira pelo Dock junta todos. Em 01/12/2026 eu disse que havia 2 itens e faltavam 4, do HD 2TB.
- **"Esvaziar" age em todos os discos:** com OK só para alguns itens, usar Apagar Imediatamente item a item.
- **Aviso "em uso" (hipótese):** pasta que não está vazia de verdade; conferir com lsof antes de culpar um programa.
- **"Em uso" não é programa aberto:** reiniciar o Finder não resolveu; a visualização por ícones conta os itens escondidos (6 na "cris") que a lista não mostra, nem com AppleShowAllFiles. HIPÓTESE: arquivos `._` órfãos ou registro corrompido.
- **Primeiros Socorros no HD da Agência:** o CEO faz, com Claude e escritório fechados, porque a sessão roda nesse disco.
- **Pasta que não apaga em exFAT (causa achada em 01/12/2026, macOS 26.6.2):** arquivos com acento no nome gravado em forma decomposta (a + til separado). O `ls` mostra, mas `stat`/abrir dá "não existe"; o Finder esconde e diz "em uso". Teste: `os.scandir` seguido de `os.stat` no mesmo nome, com um arquivo de controle acentuado.
- **Repetido em 2 discos:** "ã" (HD 1TB, 6 arquivos) e "ç" (HD 2TB, 1 arquivo), todos .m4a.mp4 de março de 2026 e com o mesmo erro.
- **Exclusão segura que funcionou:** item a item, do menor para o maior, lendo o nome na confirmação e medindo o espaço livre antes e depois (98,1 GB em segundos, sem travar).
- **Saída:** arrastar a pasta para fora da lixeira (funciona mesmo sem apagar o conteúdo) e apagar ou resgatar os arquivos num PC com Windows (HIPÓTESE). Colocar de Volta pode estar desligado.
- **Não prometer que é sobra:** "zero bytes" no Finder escondia 6 arquivos reais; olhar antes de apagar.

Ligado a [[HD externo cria arquivos ponto-underline que quebram instalacoes]] e [[Pastas de trabalho da Agencia so no HD 1TB]]. Projetos: [[Agencia IA Dream]]
