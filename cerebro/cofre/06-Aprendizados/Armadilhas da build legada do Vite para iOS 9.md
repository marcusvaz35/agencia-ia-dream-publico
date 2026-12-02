---
tipo: aprendizado
projetos: [chronos-church]
tags: [vite, plugin-legacy, terser, ios9, css, verificacao]
criado: 2026-11-29
atualizado: 2026-11-29
resumo: O terser recoloca arrow functions no bundle legado (tela preta no iOS 9), o CSS vai também dentro do JS e a lista de arquivos da versão muda
---
# Armadilhas da build legada do Vite para iOS 9

- O terser reescreve métodos como arrow functions mesmo após o Babel. Correção: `build.terserOptions.compress.arrows = false`. Conferir a árvore do código gerado com um parser.
- O bundle legado também injeta o CSS num `<style>`; numa simulação é preciso retirar essa cópia, senão o resultado engana.
- O `index.html` ganha arquivos em `data-src`; quem compara versões (atualização automática) precisa contar esse atributo, senão recarrega em ciclo.
- Ao simular aparelho antigo, apagar só o que falta de verdade: remover `Array.from` (que o Safari 9 tem) gerou tela preta falsa.

Projetos: [[chronos-church]] · ver [[App web se atualiza sozinho apos deploy]]
