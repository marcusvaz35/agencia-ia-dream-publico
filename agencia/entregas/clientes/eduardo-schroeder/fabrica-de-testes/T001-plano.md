# T001: abertura do texto das 18:00

**Status:** registrado em 23/11/2026, antes do primeiro post do teste. Nada foi alterado no Instagram nem na planilha.

**Pergunta:** abrir com "Já percebeu…" traz mais compartilhamento que abrir com uma lista direta ("Sinais de…", "Coisas que…", "Regras de…", "Hábitos que…")?

**Métrica:** compartilhamentos por mil visualizações, lidos em "Ver insights" cerca de 24 horas depois do post.

**Mantido igual:** texto longo sobre vídeo do Eduardo, 18:00, mesma música e legenda `@schroedereduardo`.

## Calendário

Os 8 primeiros posts já estavam agendados desde 15/11, conforme `calendario-agendado.md`.

| Post | Variante | Texto | Tema | Medir em | Situação |
|---|---|---|---|---|---|
| 24/11 | Já percebeu | Seis meses | disciplina | 25/11, 18:00 | agendado |
| 25/11 | Lista direta | Guardar o que conquistou | dinheiro | 26/11, 18:00 | agendado |
| 26/11 | Já percebeu | Casamento e empresa | família e empresa | 27/11, 18:00 | agendado |
| 27/11 | Lista direta | Visão de dono | liderança | 28/11, 18:00 | agendado |
| 28/11 | Já percebeu | O ambiente decide | hábitos | 29/11, 18:00 | agendado |
| 29/11 | Já percebeu | Empresas que não esconderam a fé | fé e trabalho | 30/11, 18:00 | agendado |
| 30/11 | Lista direta | O que a crise ensina | dinheiro e superação | 01/12, 18:00 | agendado |
| 01/12 | Lista direta | Hábitos de empresas grandes | negócio | 02/12, 18:00 | agendado |
| 04/12 | Já percebeu | a criar | a definir | 05/12, 18:00 | falta texto e OK do CEO |
| 05/12 | Lista direta | a criar | a definir | 06/12, 18:00 | falta texto e OK do CEO |

O veredito sai depois da medição de 06/12, se os 10 posts tiverem 300 visualizações ou mais.

## Limites do teste

- Os temas não são iguais entre as variantes, então o assunto pode influenciar o resultado.
- Os dias da semana também variam.
- São 10 posts. Um vencedor aqui é um sinal para este perfil e este período, não uma regra geral.
- O post de 23/11 não entra, porque saiu antes do registro do teste.

## Como lançar cada medição

A rotina `linha-editorial-eduardo-postagens` mede sozinha, na passagem das 19:20, com nova tentativa às 22:20. A leitura só vale entre 24 e 30 horas depois do post.

```bash
python3 ferramentas/fabrica-testes.py medir --cliente eduardo-schroeder --teste T001 --variante "Já percebeu" --post "<link do post>" --publicado AAAA-MM-DDTHH:MM --views <visualizações> --valor <compartilhamentos>
```
