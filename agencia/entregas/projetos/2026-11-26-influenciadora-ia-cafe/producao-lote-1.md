# Bia: produção do lote 1 (3 primeiros posts), plano e custo (26/11/2026)

O CEO aprovou começar pela ordem sugerida: Ideia 10 → Ideia 1 → Ideia 3. Base: `referencias-5-3.md`.

**Status:** NADA gerado. Este plano espera o OK do lote, com o custo abaixo.

## Como cada post é feito
- **Imagem com rosto:** Seedream 5.5 com a ficha C como referência, 2K, 9:16. Custa **50 créditos** por imagem.
- **Vídeo:**
  - Kling 2.5 em 720p no "modo relax", **grátis** (cerca de 2 min cada);
  - foto→vídeo quando tem rosto; texto→vídeo quando são só mãos.
- **Montagem:** no nosso editor (texto na tela, cortes e legenda), sem custo. Sem música: ela entra pela biblioteca do Instagram na hora de postar.

## Post A: Ideia 10, "Vantagem de ser IA: eu consigo estar em 3 lugares ao mesmo tempo" (fixado)
- **Reel:** 10 a 12 s, com texto no topo.
- **Imagem 1:** um loft-escritório com **três Bias** (o mesmo rosto da ficha C, roupas diferentes):
  - à esquerda, numa reunião no notebook, de blazer creme;
  - no meio, passando café coado, de tricô caramelo;
  - à direita, caminhando na esteira, de roupa de academia.
- **Vídeo:** a mesma cena ganha vida (5 s), e o último quadro congela com o texto final.
- **Texto:** abre com "Vantagem de ser IA:" / "eu consigo estar em 3 lugares ao mesmo tempo" e fecha com "eu não existo… e a minha agenda tá cheia ☕".
- **Custo:** 1 imagem (50) + 1 de reserva, caso a primeira saia com rostos diferentes (50) = **até 100 créditos**. O vídeo é grátis.

## Post B: Ideia 1, "Você vai tomar um café coado mineiro de verdade pela primeira vez"
- **Reel:** 35 a 45 s, **só mãos** (sem rosto), câmera de cima, legenda narrativa em 2ª pessoa, sem fala.
- **7 tomadas de 5 s:**
  1. chaleira esmaltada fervendo;
  2. coador de pano no suporte de madeira;
  3. pó caindo da colher;
  4. a água "florescendo" o pó;
  5. o café pingando na xícara de ágata;
  6. as mãos de manga de tricô caramelo segurando a xícara;
  7. o vapor subindo com a luz da janela.
- **Legenda na tela (rascunho):**
  - "Você vai tomar um café coado mineiro de verdade pela primeira vez."
  - "Primeiro, a água. Quente, mas sem ferver."
  - "O coador de pano. O mesmo da casa da vó."
  - "Agora o pó. Sem pressa."
  - "Repara: ele respira."
  - "Devagar, em círculo."
  - "Pronto. Sente o cheiro?"
  - "Bem-vindo a Minas. ☕"
- **Custo:** **grátis.** As tomadas sem rosto saem direto de texto→vídeo no Kling 2.5 em 720p (modo relax).
- **Cuidado:** só "quente, mas sem ferver", sem temperatura em graus, porque não temos fonte técnica conferida. Nada de "faz bem à saúde".

## Post C: Ideia 3, "POV: minha avó mineira passa um café melhor que o meu 🥲"
- **Reel:** 12 a 15 s, texto em caixa branca no topo, sem fala.
- **Precisa da personagem nova "Vó da Bia":** mineira de 70+ anos, cabelo grisalho preso, avental, cozinha de fazenda com fogão a lenha e coador de pano. Também é IA, e o rodapé diz isso.
- **Ficha da Vó:** 2 opções no Seedream = **80 créditos**.
- **2 cenas:**
  - a Bia tentando passar o café, fazendo careta ao provar;
  - a Vó passando o café com calma e a Bia rindo ao lado.
  - Custo: 50 + 50 = **100 créditos**.
- **2 vídeos** a partir das cenas: grátis.
- **Custo total:** **180 créditos**.

## Total do lote 1
| Post | Créditos (máximo) |
|---|---|
| A: 3 lugares | 100 |
| B: café coado | 0 |
| C: avó mineira | 180 |
| **Total** | **até 280 créditos** (saldo atual por volta de 30,7 mil) |

Os vídeos são todos grátis em 720p. Se depois algum for para 1080p, custa 325 por clipe de 5 s, com OK à parte.

## Andamento (26/11/2026)
- **OK do CEO:** "Sem a Vó por enquanto". O post C ficou de fora; seguem A e B.
- **Post A:**
  - imagem das 3 Bias gerada no Seedream (50 créditos, criação `dtNnfgHXSL`), sem precisar da reserva;
  - vídeo de 5 s em geração no Kling 2.5 (720p, grátis).
- **Post B: mudança de custo.** O Kling 2.5 grátis **só gera a partir de uma foto inicial**; não aceita texto→vídeo (o botão fica desativado sem a foto). Então cada tomada de mãos precisa de 1 imagem antes:
  - Seedream 5.5, **1K, 9:16: 25 créditos por imagem** (cheio 42, com 40% de desconto);
  - 1K basta, porque o vídeo sai em 720p;
  - 7 tomadas = **175 créditos**. Opção mais barata: 4 imagens com 2 movimentos cada = **100 créditos**;
  - os vídeos continuam grátis.
  - Aguarda o OK do CEO para esse custo extra.
- **Gerado (OK "Só 4 imagens (100)"):**
  - 4 imagens 1K no Seedream (100 créditos): chaleira `Xm6YJhlBfo`, coador `MBy2gQZDCm`, mãos com o pó `ov3cyZb829`, mãos com a xícara `9ZblCyPNYZ`;
  - 8 vídeos grátis (Kling 2.5, 720p, 2 por imagem);
  - o vídeo do post A também está pronto.
- **Trava para montar:** os vídeos não chegam ao Mac.
  - O download do Chrome não salva.
  - O recebedor local (`ferramentas/receber-midia-bia.py`, porta 8799) responde, mas o Chrome segura o envio da página para o Mac, provavelmente esperando uma permissão do CEO ("acessar a rede local" ou "baixar vários arquivos").
  - A montagem (`montar_reels.py`) está pronta e espera os arquivos em `midia/`.
