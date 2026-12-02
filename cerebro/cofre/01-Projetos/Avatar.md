---
tipo: projeto
projetos: [Avatar]
tags: [projeto, saas, clone-digital, video-ia]
criado: 2026-11-17
atualizado: 2026-11-17
resumo: CLONE STUDIO AI — SaaS de clone digital (HeyGen + ElevenLabs) e produção automatizada de vídeos com 6 agentes e módulo Faceless
---
# Avatar

**Pasta:** `/Volumes/HD 1TB/Avatar/clone-studio`
**O que é:** CLONE STUDIO AI — app web onde o usuário cria o próprio clone digital (rosto, voz, jeito de falar) e produz vídeos automaticamente; tem módulo Faceless e SCENE AI (troca de cenário). Seis agentes: JADE, RUI, DIRETOR, CLONE, FACELESS, EDITOR. Desenvolvido em 7 fases.
**Stack:** Next.js 16 + Tailwind 4 + shadcn (Base UI) · Supabase (Auth, Postgres com RLS, Storage) · Inngest · HeyGen · ElevenLabs · Pexels · Shotstack/Creatomate · Bria · Anthropic (`claude-opus-5-5`)

## Padrões e decisões
- [[Clone Studio sem resultados simulados]]
- [[Next.js 16 com Supabase e shadcn Base UI]]
- [[HeyGen API v3 Digital Twin]]
- [[Termos do HeyGen limitam revender clone via API]]
- [[Clone Studio de uso pessoal]]
- [[Assistente de criacao do avatar em passos]]
- [[IA local no Mac para avatar e voz]]

## Histórico
- 2026-11-17 — Fase 1 (Fundação) construída e testada: arquitetura, banco com RLS, login/cadastro, dashboard, integrações, configurações. Aguardando o CEO criar o projeto Supabase (guia passo a passo dado).
- 2026-11-17 — CEO priorizou o clone: rosto (HeyGen v3 Digital Twin + consentimento em vídeo), voz (ElevenLabs IVC) e teste com aprovação construídos; falta testar com Supabase e chaves reais.
- 2026-11-17 — Recon público das ferramentas de avatar do HeyGen (replica/recon.md + features.csv); termos do HeyGen limitam vender como SaaS na chave própria — decisão pendente do CEO.
- 2026-11-17 — Decidido uso pessoal; acesso restrito ao e-mail do CEO (ALLOWED_EMAILS). Próximo: configurar Supabase e chaves para testar o clone.
- 2026-11-17 — Configuração do Supabase adiada pelo CEO (login GitHub com 2FA travado); teste do clone pendente.
- 2026-11-17 — Looks, gestos (motion prompt), legendas e fundo transparente construídos (0003_looks.sql); aguardam Supabase + chaves para teste.
- 2026-11-17 — CEO criou o avatar direto no app HeyGen (foto própria + movimento + voz); proposta de importar esse avatar no Clone Studio via API.
- 2026-11-17 — Assistente de criação em passos (Aparência/Movimento/Voz/Avatar), importar do HeyGen, personagens e página do avatar construídos; aguardam Supabase + chaves.
- 2026-11-17 — Supabase configurado (projeto "marcusvaz35's Project", 4 migrações aplicadas); app conecta. Falta conta do CEO + chaves HeyGen/ElevenLabs.
- 2026-11-17 — Chaves configuradas; HeyGen ok (avatar importável, carteira API US$ 0); chave ElevenLabs sem permissões; falta conta do CEO no app.
- 2026-11-17 — CEO quer IA local sem APIs; plano local (Qwen3-TTS + MuseTalk MLX + Ollama) proposto; aguarda espaço em disco e gravação para o teste de voz.
- 2026-11-17 — Motor local iniciado: Qwen3-TTS clonando voz pt-BR no Mac (sem internet); aguardando gravação do CEO.
- 2026-11-17 — Voz do CEO clonada 100% local (Qwen3-TTS); aguardando aprovação antes do lip-sync local.
- 2026-11-18: vídeo de referência do clone recebido; 1º teste de lip-sync local (MuseTalk MLX + voz clonada) em execução.
- 2026-11-18: 1º lip-sync local entregue (MuseTalk MLX + voz Qwen3-TTS, ~15 min p/ 9 s); aguardando avaliação do CEO.
- 2026-11-18: CEO reprovou o lip-sync local (MuseTalk) e a voz v1; voz v2 com fala natural enviada; caminho da boca (GPU alugada / HeyGen / Mac) aguardando decisão.
- 2026-11-18: voz v2 aprovada como "um pouco mais parecida"; teste de clone no MiniMax Audio aguardando login do CEO.
- 2026-11-18: voz clonada no MiniMax Audio (prévia pt-BR gerada, não salva); aguardando aprovação do CEO.
- 2026-11-18: voz do CEO aprovada e salva no MiniMax Audio ("Marcus - Clone Studio"); integração via API pendente de OK.
- 2026-11-18: motor de boca LatentSync (fal.ai) + tela Boca IA construídos; aguardando FAL_KEY do CEO para o primeiro teste.
- 2026-11-19: webcam liberada (ffmpeg de teste de câmera travado desde 17/11 encerrado).
- 2026-11-26: LongCat-Video-Avatar 1.6 analisado (seguro com ajustes) e kit de implantação em GPU preparado; aguardando escolha fal.ai × GPU própria.
- 2026-11-26: plano "motor próprio" com LongCat (guardar pesos, gerar em GPU alugada, treino LoRA depois); bloqueado por falta de espaço no HD 1TB.
