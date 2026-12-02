---
tipo: stack
projetos: [AI Sales]
tags: [telalink, github, release, instalador, mac]
criado: 2026-11-28
atualizado: 2026-11-28
resumo: Onde pegar o link do instalador do TelaLink e o aviso do macOS na instalação
---
# Releases do TelaLink no GitHub

Projeto: [[AI Sales]]

- Instaladores (`.dmg` do Mac e `.exe` do Windows) saem nas releases do repositório do TelaLink; antes de passar um link, consultar a release `latest` pela API do GitHub em vez de citar de memória.
- O app também usa as releases para o aviso de atualização.
- O Mac só tem instalador para chip Apple (arm64).
- O app é assinado com certificado próprio, não da Apple: o macOS pode bloquear na primeira abertura — liberar em Ajustes do Sistema → Privacidade e Segurança → Abrir Mesmo Assim.
