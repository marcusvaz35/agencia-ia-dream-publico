---
tipo: stack
projetos: [Avatar]
tags: [nextjs, supabase, shadcn, base-ui]
criado: 2026-11-17
atualizado: 2026-11-17
resumo: Pegadinhas do Next.js 16 (proxy.ts, cacheComponents, typegen) com @supabase/ssr e shadcn base-nova (Base UI, render em vez de asChild)
---
# Next.js 16 com Supabase e shadcn Base UI

Visto no [[Avatar]]:
- Next 16: o antigo `middleware.ts` agora é `src/proxy.ts` (exporta `proxy`). Docs locais em `node_modules/next/dist/docs/`.
- `create-next-app` liga `cacheComponents` — com login por cookie, desligar (senão `cookies()` exige Suspense).
- `PageProps<"/rota">` só tipa depois de `npx next typegen` (ou dev/build).
- `@supabase/ssr` 0.12: `setAll(cookiesToSet, headers)` — copiar também os headers no proxy.
- shadcn estilo `base-nova` usa Base UI: não há `asChild`; usar `render={<Link …/>}` ou `buttonVariants()` num `<Link>`. O Toaster vem com `next-themes`; trocar por `theme="dark"` fixo se não usar tema.
- No HD externo exFAT: ignorar `**/._*` no ESLint e no tsconfig e rodar `dot_clean -m .` (ver [[HD externo cria arquivos ponto-underline que quebram instalacoes]]).
- Preview do app: `.claude/launch.json` precisa ficar na pasta raiz da sessão (`npm --prefix clone-studio run dev`).
