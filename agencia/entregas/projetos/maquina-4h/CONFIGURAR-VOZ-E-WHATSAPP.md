# Configurar a voz do Eduardo (ElevenLabs) e o envio no WhatsApp

**Regra de segurança:** as chaves ficam SÓ num arquivo no seu Mac, fora do projeto, que só você edita: `~/.maquina-4h/segredos.env`. Eu não digito nem vejo as chaves. Nunca cole chave no chat.

## Passo 0 — criar o arquivo (uma vez)
No Terminal, copie e cole (cria a pasta e o arquivo vazios, só seu):
```
mkdir -p ~/.maquina-4h && touch ~/.maquina-4h/segredos.env && chmod 600 ~/.maquina-4h/segredos.env && open -e ~/.maquina-4h/segredos.env
```
Vai abrir o arquivo no TextEdit. Você vai colar as linhas dos passos abaixo, uma de cada vez.

## Parte A — Voz do Eduardo (ElevenLabs)
1. Entre em elevenlabs.io, vá em **Profile → API Keys → Create API Key**. Copie a chave.
2. No arquivo, escreva a linha: `ELEVENLABS_API_KEY=` e cole a chave depois do igual.
3. Em **Voices**, ache a voz clonada do Eduardo e copie o **Voice ID** (ícone de copiar ao lado do nome).
4. No arquivo, escreva: `ELEVENLABS_VOICE_ID=` e cole o ID. Salve (Cmd+S).
5. Teste de custo zero: `node ferramentas/voz-elevenlabs.mjs roteiro.txt saida.mp3` (só mostra quantos caracteres gastaria).
6. Para gerar de verdade (gasta crédito): o mesmo comando com `--confirmar`. A máquina só faz isso com o roteiro já aprovado por você. Limite de segurança: 1.500 caracteres por vídeo. O uso fica anotado em `~/.maquina-4h/uso-voz.log`.

## Parte B — WhatsApp como documento (API oficial da Meta)
Tempo: 30–60 min, feito por você uma vez.
1. Entre em **developers.facebook.com** → **Meus apps → Criar app → tipo "Empresa"** → adicione o produto **WhatsApp**.
2. Em **WhatsApp → Configuração da API** a Meta já mostra um **número de teste** e permite adicionar **seu número** como destinatário (confirma por código no WhatsApp). Anote:
   - **ID do número de telefone** (Phone number ID)
   - o **token de acesso** (para uso contínuo, crie um **Usuário do sistema** em business.facebook.com → Configurações → Usuários do sistema → Gerar token com permissão `whatsapp_business_messaging`; o token temporário vence em 24 h).
3. No arquivo, escreva as linhas (cada uma com o valor depois do igual):
   - `WHATSAPP_TOKEN=`
   - `WHATSAPP_PHONE_NUMBER_ID=`
   - `WHATSAPP_PARA=` (seu número com DDI, só números, ex.: 5511999999999)
4. **Importante — janela de 24 h:** o WhatsApp só deixa mandar arquivo "solto" se você tiver escrito para o número da API nas últimas 24 h. Para a máquina mandar todo dia às 7:00 sem você escrever antes, crie um **modelo de mensagem** em **WhatsApp Manager → Modelos de mensagem**: categoria **Utilidade**, idioma Português (BR), **cabeçalho do tipo Documento**, corpo: `Seu vídeo de hoje está pronto: {{1}}`. Quando a Meta aprovar (costuma levar minutos), escreva no arquivo: `WHATSAPP_TEMPLATE=` e o nome do modelo.
5. Teste: `node ferramentas/whatsapp-enviar.mjs "<algum-video.mp4>" "Teste da máquina"`. O vídeo deve chegar como documento no seu WhatsApp.

## Limites honestos
- Sem o modelo aprovado, o envio automático só funciona se você tiver mandado mensagem ao número nas últimas 24 h.
- No modo de teste, a Meta só envia para números que você cadastrou como destinatários (até 5).
- Vídeos como documento aceitam até 100 MB nesse tipo de envio (nossos vídeos têm 5–40 MB).
- Nada é postado no Instagram por essa via: ela só entrega o vídeo para você aprovar.
