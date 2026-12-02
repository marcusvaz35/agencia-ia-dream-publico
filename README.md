# Agência IA Dream: cópia pública

Cópia **pública** do pacote da Agência IA Dream, para baixar em outro computador sem login.

**Baixar tudo (zip):** https://github.com/marcusvaz35/agencia-ia-dream-publico/archive/refs/heads/main.zip

Para instalar num Mac novo: descompacte, abra o Terminal na pasta e rode `bash instalar-tudo.sh --sim` (mostra o que vai fazer) e depois `bash instalar-tudo.sh`. Passo a passo completo: [NOVO-COMPUTADOR.md](NOVO-COMPUTADOR.md).

## O que tem aqui

| Pasta | O que é |
|---|---|
| `agencia/` | Agentes, comandos, ganchos, `CLAUDE.md`, `PROJETO.md`, `docs/`, `conhecimento/`, `ferramentas/`, escritório 3D, fichas dos clientes e entregas em texto |
| `claude-global/` | `CLAUDE.md` global, as skills próprias da Agência, os ganchos, a memória e o texto das tarefas agendadas |
| `cerebro/` | O cofre do Obsidian (segundo cérebro) e o motor dele |
| `preferencias/` | O jeito de trabalhar do dono |
| `instalar-tudo.sh` | Instala tudo sem apagar nada (`--sim` mostra antes) |

## O que NÃO está aqui (e por quê)

- **EDIT IA PRO** (`editor-video`) e as **skills de terceiros** (HyperFrames, media-use, real-sfx, replica, reverse-any-video, style-sampling): têm dono e licença própria, que não permitem redistribuir. Ficam no repositório privado (precisa estar logado no GitHub) ou se instalam pela origem de cada uma.
- **Conversas e lista de leads do social selling**: são de pessoas de fora. No cofre, os nomes delas viraram `[lead]`.
- **Senhas, tokens e logins**: vão por AirDrop (`segredos.env`) ou se faz login de novo.
- **Vídeos, áudios e imagens grandes**: ficam no HD.
