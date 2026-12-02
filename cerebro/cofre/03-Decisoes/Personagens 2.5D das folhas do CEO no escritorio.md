---
tipo: decisao
projetos: [Agencia IA Dream]
tags: [decisao, escritorio-3d, personagens]
criado: 2026-11-19
resumo: Para os personagens das folhas do CEO ficarem idênticos e grátis, usar sprites 2.5D recortados das próprias folhas (não modelo 3D por IA), configurados por JSON
---
# Personagens 2.5D das folhas do CEO no escritório
- 19/11/2026: o CEO mandou 9 folhas de personagem (frente/3-4/perfil/costas, expressões, poses sentado/andando/comemorando) e pediu que ficassem "bonitos como nas imagens, sem distorção", só com ferramentas grátis, feito pelo Claude, se possível por JSON.
- Decisão: sprites recortados das folhas (recorte de pessoa do macOS Vision, fundo transparente) mostrados como billboard no eixo vertical; troca de vista pelo ângulo da câmera e de pose pelo estado (trabalhando sentado, parado, andando, comemorando); retrato/expressões no painel. Manifesto `escritorio/personagens/personagens.json`; página de conferência `teste-folhas.html`.
- Por quê: modelo 3D gerado por IA (TRELLIS) distorce rosto e trava por cota (ver [[Personagens Pixar exigem modelo 3D de verdade]]); o sprite preserva a arte. Limite: imagem plana, membros não mexem.
- Folhas em `escritorio/referencias-personagens/folhas-2026-11-19/`. Imagem 1 mapeada para o especialista-instagram (CEO escreveu "editor de podcast"; confirmar).

Projetos: [[Agencia IA Dream]]

- Atualização 19/11/2026 (mesmo dia): o CEO pediu movimento humano e depois "faça o modelo 3D desses personagens". Sprites ficam como RESERVA; os recortes de frente/perfil/costas viram entrada multi-vista para gerador 3D grátis (Hunyuan3D-2 ou TRELLIS no Hugging Face) + Blender (esqueleto e animações CC0 Quaternius). Exige OK do CEO para instalar o Blender e enviar as folhas ao Hugging Face; começar pelo gerente e mostrar antes dos outros 8.
