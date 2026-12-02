# Regras comuns das skills edit-* (Agência IA Dream)

Lidas uma vez por sessão por todas as skills de edição. Mudou uma regra geral? Mude aqui, não em cada skill.

Projeto: `/Volumes/HD 1TB/Agencia IA Dream`. Ferramentas: `/Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao` (scripts em `scripts/`, Python do sistema `python3`; para PIL/numpy/corte por onda use `uv run --directory ~/.claude/skills/editor-video python …`).
Perfil: `/Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/perfis/<nome>/` (padrão `agencia`; o nome vem do estado do vídeo). Guias de ofício: `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/fluxo-de-edicao/guias/`.
Quem manda no gosto: o CEO e os padrões da Agência (notas 🧠, `conhecimento/`, CLAUDE.md). O fluxo é o jeito de trabalhar; em conflito, vale o padrão da Agência.

## 1. Conversa e segurança
- Falar com o CEO em português do Brasil, curto, uma decisão por vez.
- Nunca mover, renomear ou apagar arquivos do CEO ou do projeto. Tudo o que o Claude gera fica em `_CLAUDE/` (dentro da pasta do vídeo) ou na pasta de entrega.
- Nunca sobrescrever entrega: versão nova (`_v02`, `_v03`). Apagar = mover para `_CLAUDE/_espera/`.
- Trabalhar em CÓPIA do bruto; original intocado.
- **Nada vai ao ar sem o OK do CEO** (postar, agendar, enviar, gastar). Versão leve é só prévia: nunca publicar.
- Números só medidos (ffprobe, ebur128, portão); nunca inventar. Marcar ESTIMATIVA/HIPÓTESE.

## 2. Estado do vídeo sem ler inteiro
`_CLAUDE/projeto.json` é lido e mudado sempre pelo script de estado:
- `python3 /Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/scripts/estado.py <pasta> status` — etapas, pendências, alertas, aprendizados;
- `python3 /Volumes/HD 1TB/Agencia IA Dream/ferramentas/edicao/scripts/estado.py <pasta> <bloco>` (midia, transcricao, cortes, motions, camera, sfx…) — resumo; `--json` completo; `--item <id>` um item;
- `--set <caminho> <valor>`; `--etapa <etapa>=<status>`; `--pendencia <etapa> "<texto>"`; `--resolver <id>`; `init` cria o estado.
Etapas (ordem): iniciar, preparar, cortes, motion_mapa, assets, motion_render, camera, sfx, entrega. Status: pendente, em_andamento, aguardando_aprovacao, aguardando_ceo, concluido, nao_precisa.
Tempos de corte e marcadores ficam no **tempo do arquivo de origem**. Ids estáveis (s001, mo04, cam07, sfx12, m001, p01): é por eles que o CEO pede ajustes.
Anel do escritório 3D: `node /Volumes/HD 1TB/Agencia IA Dream/escritorio/progresso.mjs <slug-do-agente> <feito> <total> "<etapa curta>"`.

## 3. Caderno de aprendizados (`_CLAUDE/aprendizados.md`)
Anotar na hora, na revisão de qualquer etapa, toda correção, elogio ou preferência que vale para outros vídeos ("zoom mais sutil", "esse som ficou ótimo"). "Tira essa frase" não anota (só deste vídeo). Na dúvida: "(talvez só deste vídeo)".
Formato: `- [ ] <etapa> · <o que foi pedido> · <dd/mm>`; aplicado: `- [x] … → <onde entrou>`; só daquele vídeo: `- [-] …`. Nunca apagar linhas. Anotar não é mudar: as skills só mudam quando o CEO pedir (seção 5). A correção do CEO que vale sempre também é registrada no cofre pelo curador do segundo cérebro.

## 4. Trechos, ponto salvo e fechar etapa
- Cortes e plano de animação olham o vídeo inteiro; render, câmera e som podem ir por trecho ("até 3:00", "o gancho"). Um item pertence ao trecho em que começa.
- **Ponto salvo:** trecho/etapa terminado, revisões aplicadas, entrega gerada. Só aí sugerir `/clear` e `/editar`.
- **Pendência:** pedido ainda não aplicado é anotado na hora (`--pendencia`) e aparece no status.
- **Fechar etapa** (aprovada inteira): `--etapa <etapa>=concluido`, dizer quantos aprendizados ficaram anotados, sugerir `/clear` e `/editar`.
- Se algo travado mudar depois (corte mudou depois das animações), avisar o que precisa ser refeito.

## 5. Aplicar os aprendizados (quando o CEO pedir)
1. Ler as linhas `- [ ]`. 2. Propor onde cada uma entra: gosto → perfil (`estilo-*.md`, `identidade.md`, `catalogo.md`); ofício → skill da etapa; vale para todas → este arquivo. 3. O CEO filtra; gravar só o aprovado (mostrar antes o texto das mudanças maiores); marcar cada linha.

## 6. Revisão pelo chat (sem programa)
O CEO assiste ao vídeo pronto e corrige pelo chat citando o tempo da entrega ("1:12 mais lento") ou o id (mo04). Ajustar só o citado, gerar versão nova, conferir de novo, anotar aprendizados. Primeira vez de um formato de entrega novo: arquivo de teste curto que o CEO confere.

## 7. Modo rápido e velocidade (CEO, 18/11/2026)
- O painel de edição ao vivo foi REMOVIDO a pedido do CEO ("não é o que eu queria"); backup em `ferramentas/edicao/antigo/ao-vivo-removido-2026-11-18/`. Não abrir painel nem servidor.
- Eventos do vídeo continuam em `_CLAUDE/eventos.jsonl` (`estado.py <pasta> --evento …`), só como registro.
- Velocidade: scripts calculam e o Claude decide; `/editar rápido` (só gancho e aprovação final); prévias e intermediários com VideoToolbox (medido neste Mac: 40 s de vídeo em 4,5 s contra 25,9 s no libx264 slow); render final de qualidade pelo motor existente.

## 8. Portão PAE (CEO, 30/11/2026)
Antes do primeiro corte ou roteiro, preencher a Ficha PAE de `/Volumes/HD 1TB/Agencia IA Dream/conhecimento/metodo-pae-viralizacao.md` no briefing do vídeo (Ponto em comum, Algo novo, Emoção e em que segundo ela bate). Em corte de fala, os três pilares têm de estar no trecho escolhido; se não estiverem, escolher outro trecho.
