---
tipo: decisao
projetos: [Avatar]
tags: [clone-studio, acesso, heygen, seguranca]
criado: 2026-11-17
atualizado: 2026-11-17
resumo: CEO decidiu que o Clone Studio é só para ele (não SaaS) — chaves próprias, acesso só por e-mail em ALLOWED_EMAILS e cadastro do Supabase desligado
---
# Clone Studio de uso pessoal

Decidido pelo CEO em 17/11/2026 ("Só para mim"), depois do recon que mostrou que os termos do HeyGen limitam revenda ([[Termos do HeyGen limitam revender clone via API]]).
- Um único dono, usando as próprias chaves (HeyGen, ElevenLabs…). Sem chave por cliente nem cobrança entre usuários.
- Acesso fechado: `ALLOWED_EMAILS` no `.env.local`, checado no proxy, páginas, rotas de API que gastam créditos e no cadastro; desligar "Allow new users to sign up" no Supabase depois de criar a conta.
- Motivo do bloqueio: qualquer pessoa com o endereço do app poderia se cadastrar e gastar os créditos do CEO.

Projeto: [[Avatar]]
