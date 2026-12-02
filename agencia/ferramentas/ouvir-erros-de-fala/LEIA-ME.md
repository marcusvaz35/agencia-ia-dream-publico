# Achar erro de fala antes de montar (gaguejo, recomeço, "não, vamos lá")
1. `corta.py <pasta de wav> <etiqueta>`: janelas de 3 s a cada 1,5 s.
2. `whisper-cli -nf -nt -otxt --prompt "Hã, é... a, a gente, o, o nosso, não, peraí, faz de novo."` em todas (3 processos): o prompt com tropeços faz o Whisper escrever o gaguejo em vez de limpar. Desconfie de palavra estranha no meio ("pra quem Kim Kuhn").
3. `susp.py`: palavra que demora demais para o tamanho. `repete.py`: som parecido repetido logo depois.
4. Suspeito: ouvir janelas curtas do BRUTO, começando antes e terminando depois do corte.
5. `encosta.py`: encosta começo e fim no silêncio real.
6. `ve.py`: lista sons repetidos e DESENHA o espectrograma de cada um. **O desenho manda:** se o mesmo padrão aparece duas vezes seguidas, é erro, mesmo que o Whisper (inclusive em janela curta) escreva a frase limpa. Foi assim com "que eu mais go… que eu mais gosto".
