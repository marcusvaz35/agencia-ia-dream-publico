---
tipo: padrao
projetos: [chronos-church]
tags: [web, ios9, ipad, safari, vite, tailwind, compatibilidade]
criado: 2026-11-29
atualizado: 2026-11-29
resumo: Para React/Vite/Tailwind abrir no iOS 9 sem afetar aparelhos atuais: plugin-legacy, CSS com valores reserva e ajustes só por detecção de recurso
---
# Site moderno abrir em iPad antigo

**Contexto:** o site precisava abrir num iPad com iOS 9.3.6 sem mudar nada nos aparelhos atuais.
**O que fazer:**
- `@vitejs/plugin-legacy` com alvos `ios >= 9`, polyfill de `fetch`, `build.cssTarget: 'safari9'` e `browserslist`.
- Plugin PostCSS: `rgb(r g b / a)` vira `rgba()`, expandir `inset`, trocar `#0000`, reserva antes de `min()`/`clamp()`, repetir regras que usam `:where()`.
- Script antigo no HTML detecta falta de grid e de gap em flex e liga classes no `<html>`; só então valem as regras de reserva.
- No código: sem `Intl` no iOS 9 (formatar data na mão); `connect()` de áudio não pode ser encadeado.
- Conferir o certificado do site com TLS 1.2 e raiz antiga.
**Como provar:** comparar estilos calculados antes/depois no navegador atual; simular o antigo (forçar bundle legado, apagar só APIs que faltam, remover CSS não suportado). Simulação não substitui o aparelho real.

Projetos: [[chronos-church]]
