---
tipo: stack
projetos: [Agencia IA Dream]
tags: [stack, instagram, automacao]
criado: 2026-11-11
atualizado: 2026-11-30
resumo: Agendar Reels pelo instagram.com: Postar → enviar → corte Original → Avançar ×2 → legenda → Programar conteúdo → data/hora → Programar
---
# Agendar posts no Instagram web

- Input de arquivo escondido: mostrar via JS e enviar com file_upload (limite **10 MB** por envio → gerar versão leve < 9,5 MB).
- Hora/minuto: focar `[aria-label="Hours"]`/`[aria-label="Minutes"]` e digitar.
- Conferir em instagram.com/scheduled_content/.

Projetos: [[Agencia IA Dream]]

- Fluxo que funcionou em 12/11 (4 Reels): Programar conteúdo → mostrar o input de arquivo por JS e `file_upload` → ícone de corte (canto inferior esquerdo da prévia; a posição varia) → **Original** → Avançar ×2 → legenda (digitar `@schroedereduardo ` com espaço final fecha a lista de menções) → rolar até Data/Hora → seletor de data abre calendário → clicar Hora (triple_click) e digitar `18` → Programar. A hora padrão vem como 19:00. Conferir em scheduled_content (vista semanal).

- Atalho estável (12/11, janela larga 1568x750): clicar por JS nos botões de texto exato ("Concluir", "Programar conteúdo", "Avançar", "Programar"); ícone de corte em (538,638) e "Original" em (563,453); legenda em (1030,190) e digitar `Amém 🙏🏻` direto; data: abrir o seletor em (1058,367) e clicar o dia; hora: triple_click em (945,432) e digitar `06` (ou `18`); depois "Programar" e esperar "foi programado". Coordenadas variam com o tamanho da janela — conferir com uma captura no 1º post.

- Cuidado (12/11, janela 1534x784): a posição dos campos Data/Hora muda conforme o scrollIntoView e se há faixa de notificação; SEMPRE tirar uma captura após rolar até a hora e só então clicar (data ~(1058,408) e hora ~(950,473) numa variação; ~(1058,448) e ~(950,513) em outra). Conferir `Data/Hora` pelo texto do diálogo antes de Programar.

- Carrossel (12/11): Postar → Publicação → file_upload de vários PNGs de uma vez (ordem do nome) → só aparece corte 4:5/1:1 (escolher 4:5 para imagens 1080x1350) → Avançar ×2 → legenda → Data/Hora → Programar. O seletor de hora pode errar (mostrou 00:00): conferir o valor antes de Programar. Conferir em scheduled_content após recarregar.

- 14/11/2026 (@marcusvazb): ao programar, o rótulo "feito com IA" fica desligado e "Compartilhar no Facebook" vem LIGADO por padrão — perguntar ao CEO. Algumas contas não aceitam ser marcadas (o @ some ao salvar). Conferir sempre na vista semanal de scheduled_content (avançar com a seta para a semana certa).

- 15/11/2026: o calendario-agendado.md pode estar desatualizado (o CEO mexe na conta) — sempre conferir scheduled_content antes de excluir/substituir. Na conta do Eduardo, "Compartilhar no Facebook" não aparece no diálogo.
- 15/11/2026: a janela do Chrome pode mudar de tamanho no meio do fluxo e o clique do corte cai errado (sai quadrado e sem legenda) — conferir 9:16 e a legenda na tela antes de Programar.
- 15/11/2026: dois agentes no mesmo Chrome funcionam em abas separadas, mas quando um fecha a aba pode fechar o grupo de abas do outro — quem continuar deve reabrir aba e conferir em scheduled_content o que já foi programado antes de seguir (não duplicar).

- 22/11/2026: arquivo cheio acima de 10 MB sem servidor local: dividir com `split -b 9500000`, criar um input de arquivo próprio na página com ouvinte de `change`, enviar cada parte em uma chamada separada de `file_upload` (em `browser_batch` o limite soma tudo e falha), juntar em Blob por nome, conferir tamanho e SHA-256 e passar ao input do Instagram com DataTransfer. Funcionou com 82,8 MB. Ao desligar o Facebook, escolher "Não compartilhar este reel", nunca "todos os reels".
- 23/11/2026: para trocar o vídeo de um post programado: montar e conferir o arquivo novo na página antes, abrir o card e conferir a legenda, "Excluir conteúdo programado", e só então programar o novo (assim nunca há dois cards iguais para confundir na exclusão). A hora dos outros posts pode mudar fora da sessão: reler na agenda antes de afirmar que há conflito.
- 23/11/2026: o envio em partes também funcionou para publicar na hora um Reel de 160 MB (17 partes). No menu lateral, abrir o ícone de criar por clique na tela; o clique por texto "Postar" não acha o botão. Em "Compartilhando", esperar sem fechar: levou cerca de 2 min e meio.

## Trava por código e capa (30/11/2026)
- Antes de cada "Programar", uma conferência por código compara legenda, contador (18/2.200 para `@schroedereduardo `), data, hora, rótulo de IA e nome do arquivo, e para o lote se algo diferir. Depois do clique, espera "Seu reel foi programado." antes do próximo. ~75 s por post.
- **Voltar da tela de detalhes para "Editar" zera o contador da legenda (0/2.200)**, mesmo com o texto aparecendo: apagar e digitar a legenda de novo antes de programar.
- **Capa:** se o 1º quadro do vídeo é preto, arrastar a caixinha em "Foto da capa" (clicar não muda) até um quadro com imagem.
- 30/11/2026: lote de 4 com prints do CEO (11 a 14/12) pelo mesmo caminho; posição do botão da ponte muda com o zoom da janela, conferir no print antes de clicar.

## Conta pessoal ou recém-convertida não programa (30/11/2026)
- Conta **pessoal** não tem "Programar" no computador e `scheduled_content` diz "Esta página não está disponível". Trocar em Configurações → Tipo de perfil e ferramentas → Criador de conteúdo. A troca torna o perfil **público** e aprova pedidos pendentes: pedir OK do CEO antes do último clique.
- **Logo depois da troca, "Programar" ainda não aparece** (tela de criar, painel e scheduled_content). Não prometer programação pelo computador em conta nova: conferir no dia seguinte ou programar pelo celular.
- O computador não oferece música da biblioteca no Reel (só liga e desliga o som do arquivo). Para usar o áudio de outro vídeo: no celular, página do áudio → Usar áudio. O link do áudio está no cabeçalho do post (`/reels/audio/<id>/`).
- Chave "Perfil gerado por IA" em Editar perfil (salva na hora).
- Leitura seguida de posts: `/p/<código>/` começou a falhar e `/<perfil>/reel/<código>/` abriu, com ~20 s entre páginas. Parar ao primeiro sinal de limite.
- 01/12/2026: a janela do Chrome mudou de 1534x784 para 1568x750 logo depois do 1º clique, e o clique do corte caiu fora e abriu "Descartar post?" (Cancelar volta sem perder nada). Clicar em "Selecionar corte" e nos campos Hours/Minutes por referência (find), não por coordenada. A hora se confere por `aria-valuenow` (o `value` vem vazio). Envio em 8 partes + SHA-256 + programação: cerca de 3 min.
