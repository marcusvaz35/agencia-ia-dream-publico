---
tipo: stack
projetos: [Avatar]
tags: [heygen, api, digital-twin, avatar, video-ia]
criado: 2026-11-17
atualizado: 2026-11-17
resumo: HeyGen API v1/v2 desligada em 31/10/2026; usar v3 (developers.heygen.com) — Digital Twin por API, consentimento em vídeo pela própria pessoa, upload direto e geração de vídeo
---
# HeyGen API v3 — Digital Twin

Visto no [[Avatar]] em 17/11/2026 (docs: developers.heygen.com; docs.heygen.com redireciona).
- **v1/v2 desligadas em 31/10/2026** — não usar `/v2/video/generate` nem `upload.heygen.com`.
- Auth: header `x-api-key`. Respostas em `{ data }`, erros em `{ error: {code, message} }`.
- Upload grande: `POST /v3/assets/direct-uploads` (filename, content_type, size_bytes) → PUT no `upload_url` com `upload_headers` → `POST /v3/assets/{id}/complete`. Upload simples `POST /v3/assets` (até 50 MB).
- Digital Twin: `POST /v3/avatars` `{type:"digital_twin", name, file:{type:"asset_id"}}` → guarda `avatar_item.id` (look = avatar_id do vídeo) e `avatar_group.id`. Vídeo de 15–600 s, ideal ~2 min 1080p, mp4/webm. Já clona a voz (`default_voice_id`).
- Consentimento nível 1 (todos os planos): `POST /v3/avatars/{group}/consent {reroute_url}` → link de 24 h onde **a própria pessoa grava uma declaração em vídeo**. Sem webhook: consultar `GET /v3/avatars/{group}` (`consent_status`) e `GET /v3/avatars/looks/{look}` (`status`: processing | pending_consent | failed | completed).
- Vídeo: `POST /v3/videos` `{type:"avatar", avatar_id, script+voice_id | audio_asset_id, aspect_ratio, resolution}` → `GET /v3/videos/{id}` (`video_url` pré-assinado que expira: copiar para o Storage).
- Teste de chave/saldo: `GET /v3/users/me`. Não confirmado na doc: qual plano permite Digital Twin pela API; enum de `engine` diverge (avatar_iv x heygen-avatar-6) — escolher por `supported_api_engines`.
- ElevenLabs IVC: `POST /v1/voices/add` (multipart `name`, `files`); plano em `GET /v1/user/subscription` (`can_use_instant_voice_cloning`). PVC exige Creator+ e captcha de voz lido pela pessoa.
- **Looks:** vídeo/foto da mesma pessoa = `POST /v3/avatars` (`digital_twin`/`photo`) com `avatar_group_id` (herda o consentimento do grupo); por texto = `type:"prompt"` + `avatar_id` de referência (máx. 1000 caracteres); Look Packs = `POST /v3/avatars/looks {type:"look_pack"|"template", reference_look_id, template_id}` (pack = 5 looks, template = 2; cobra ao aceitar; exige plano pago); galeria em `GET /v3/avatars/look-templates`; listar com `GET /v3/avatars/looks?group_id=`. Apagar o último look apaga o grupo.
- **Gestos:** `motion_prompt` é texto livre (sem presets na API); em clone de vídeo só funciona com `engine:{type:"avatar_v"}`; em look de foto funciona no avatar_iv; avatar_iii não aceita.
- **Legendas:** `caption {file_format:"srt", style:"default"}` — sem fonte/cor/posição; `subtitle_url` e `captioned_video_url` no GET do vídeo.
- **Fundo transparente:** `output_format:"webm"` (recusa `background`; exige avatar treinado com matting).
- **Fluxo novo do app HeyGen (visto em 17/11/2026):** Aparência (foto) + Movimento (vídeo ~45 s; só ensina movimentos e voz) + Voz = Avatar; consentimento dentro da gravação (ler roteiro na tela + falar um código de 2 números). Pela API o equivalente é: twin por vídeo + look de foto no mesmo grupo + `engine:{type:"avatar_v", reference_look_id:<look do twin>}`; consentimento embutido só no Enterprise (`consent_video`), senão link nível 1.
- **Onde fica a chave:** app.heygen.com/developers/api (não em Settings). **Confirmado em 17/11/2026:** a API cobra de uma carteira própria (`billing_type: "wallet"`, saldo em USD), separada dos créditos do plano; com saldo 0 dá para ler (listar avatares), mas gerar vídeo falha. Avatares criados no app aparecem em `GET /v3/avatars/looks?ownership=private` (twin + look de foto no mesmo grupo).
- **ElevenLabs:** chaves ficam em elevenlabs.io/app/developers/api-keys; chaves antigas não podem ser reveladas — criar uma nova por projeto (a "Eduardo voz" é do cliente da Agência, não reutilizar).
- **ElevenLabs:** chave criada com permissões restritas responde 401 `missing_permissions` (ex.: `user_read`, `voices_read`). Para o Clone Studio a chave precisa de Text to Speech, Voices (ler/escrever) e User (ler).
