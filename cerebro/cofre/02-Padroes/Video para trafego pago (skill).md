---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [trafego-pago, anuncio, gancho, cta, b-roll, skill, edicao-de-video]
criado: 2026-12-01
atualizado: 2026-12-01
resumo: Skill video-trafego-pago — todo anúncio começa minerando as falas (também dos brutos), com régua do gancho (9 de 12), gancho puxado do meio se preciso, palavra-chave na tela, B-roll que mostra o que é dito e CTA falada e escrita
---
# Vídeo para tráfego pago (skill `video-trafego-pago`)

- **CEO (01/12/2026), as 5 regras:** (1) os 3 primeiros segundos decidem; (2) a oferta é atrativa e clara; (3) se não houver boa fala de abertura, construir, nem que seja puxando do meio do corpo; (4) texto destacando palavra-chave; (5) B-roll que faça sentido, com Magnific quando precisar.
- **Onde está:** `~/.claude/skills/video-trafego-pago/` (SKILL + gancho-e-fichas, broll, pesquisa). Ligada no agente `editor-de-video`, em `conhecimento/video-trafego-pago.md` e no `CLAUDE.md`.
- **Régua do gancho:** para quem, tensão, oferta, concreto, curto (até 3 s e 10 palavras), verdade; 0 a 2 cada, passa com 9 de 12.
- **Pesquisa (níveis marcados na skill):** TikTok pede a proposta em 3 s; Meta cita 3 tipos de gancho (promessa, intenção, pergunta) e, na venda direta, contexto com diferenciais, produto mais de uma vez, fala + música e CTA; Google ABCD pede começar no coração da história e CTA falada. Não achei estudo que prove "corte a cada 2–3 s".
- **Variação:** conceito e aparência, não só a primeira frase; quantidade pelo orçamento (opinião de agências, HIPÓTESE).
- Primeiro uso: 4 aberturas lentas (6–7 s) do lote das máquinas viraram ganchos puxados do meio. Ver [[Lote de anuncios cabeca corpo e CTA]], [[Todo conteudo passa pelo metodo PAE]] e [[Agencia IA Dream]].
- **B-roll que funcionou (01/12/2026):** foto real do produto como referência no Nano Banana 2.1 (1K, 9:16, grátis) põe a máquina da marca em clínica, academia, concessionária e copa; Kling 2.5 em 720p (grátis; 1080p cobraria 325) anima 5 s. No gancho "30 pontos de venda", 3 lugares em 3 cortes de 0,6 s. Pedir "no faces, no text"; borrar texto pequeno que a IA escreve errado; escurecer de leve atrás da legenda; "imagem ilustrativa" pequeno na tela. Motor: `motor.py ... --broll` (tabela `BR`).
