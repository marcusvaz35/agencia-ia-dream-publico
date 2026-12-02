# Revisão de segurança: pacote do dono (commit 10779cc), 24/11/2026

Revisor: `dev-seguranca`. Veredito: **APTO** para o push no repositório privado `marcusvaz35/agencia-ia-dream-dono`. O push foi feito em 24/11/2026 e o repositório foi conferido como privado (`isPrivate: true`).

## Achados
- **Crítico:** nenhum.
- **Alto-1. Servidor do escritório 3D aberto a DNS rebinding** (`agencia/escritorio/servidor.mjs:267` e `:360-388`).
  - O problema: a checagem exige que a Origem seja igual ao Host, mas não exige que o Host seja `localhost`. Um site malicioso aberto no navegador pode:
    - disparar `POST /pedido`, que roda `claude -p --permission-mode auto`;
    - ler as entregas.
  - Situação: já existe no Mac atual. O kit de 15/11 tem a correção (`HOSTS_OK`).
  - Correção: levar `HOSTS_OK` (`localhost:5173`, `127.0.0.1:5173`, `[::1]:5173` e o IP do Tailscale, se houver) e exigir que a Origem também esteja na lista em `/pedido`.
- **Médio-1. Tailscale sem senha** (`servidor.mjs:397-415`). Qualquer aparelho da rede Tailscale dispara pedidos. Correção: deixar a escuta opcional, como no kit, ou exigir um token quando o pedido vier do IP do Tailscale. Decisão do CEO.
- **Baixo:**
  1. **O servidor cai com pedido malformado.** `decodeURIComponent` e `new URL(Origin: null)` estão sem `try/catch`.
  2. **A trava do sincronizador é fraca.** Ela confere só o texto do endereço de busca. O certo é conferir o endereço de push exato, conferir se o repositório é privado e usar um gancho `pre-push`.
  3. **O sincronizador apaga pastas do pacote em silêncio.** Quando falta uma origem, ele apaga aquela pasta do pacote. O certo é abortar.
  4. **Fotos com o rosto do cliente no pacote.** São 46 quadros em `agencia/ferramentas/edicao/editor-ao-vivo-prototipo/`. Decisão do CEO: manter ou excluir.
  5. **ID da planilha da linha editorial no pacote.** Manter o compartilhamento da planilha restrito.
  6. **IPs internos no cofre** (Tailscale e Wi-Fi). Aceitável num repositório privado.

## Verificado
- **Segredos:** zero, nos 3.138 arquivos, com regex de vários provedores e busca por alta entropia.
- **Dados pessoais:** nada sensível além do que o CEO aprovou em texto.
- **`instalar-tudo.sh`:** rodado 2 vezes em HOME falso. Não tem `rm`, `sudo` nem download. Faz backup e não sobrescreve nada.
- **Ganchos:** rodam só o cérebro e o `hook.mjs` local, sem enviar dado para fora.
- **Observação:** o curador do cérebro usa o Codex (OpenAI) por padrão. Os resumos de sessão vão para a OpenAI, como já acontece hoje.

## Não verificado
- O conteúdo das 463 imagens.
- Se o 2FA está ligado no GitHub. O CEO precisa confirmar.
- O compartilhamento da planilha.
- A auditoria completa do código das skills de terceiros.
