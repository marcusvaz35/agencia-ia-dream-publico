---
tipo: aprendizado
projetos: [Agencia IA Dream]
tags: [edicao-de-video, palestra, corte, respiros, whisper]
criado: 2026-11-23
atualizado: 2026-11-23
resumo: Tirar respiros ajustando o tempo das palavras do Whisper comeu palavras em um corte de palestra; cortar pela onda com a opção "pecas" do plano e transcrever o vídeo final de novo
---
# Corte de palestra pela onda para não comer palavra
- 23/11/2026, corte "empresa e Deus" do Eduardo: a `editar_palestra.py` deixou 9 respiros. Ao apertar as bordas usando o tempo das palavras do Whisper, sumiram "infelizmente" e "só", porque o Whisper estica palavras por cima do silêncio.
- Solução: medir as pausas na onda (`corte_por_onda`, limiar + 4 dB nessa gravação), montar a lista de trechos e passar no plano como `pecas`. A palavra do Whisper fica só para a legenda.
- Novas opções do plano no estilo so-legenda, todas opcionais: `pecas`, `cauda` (fim do vídeo), `headline_bottom` e `headline_larg` (use 1500 e 800 para a caixa ficar na zona segura).
- Sempre transcrever o vídeo final em janelas curtas e comparar com a legenda. Janela longa no whisper-cli pode pular frases e parecer corte.
- O portão acusa texto da própria gravação (moletom, logo na parede): ver [[Portao reprova letreiro da propria gravacao]].
- Ver [[Palestras so legenda e com contexto]] e [[Agencia IA Dream]].
- 28/11/2026, sílabas coladas: quando o fim de uma palavra cola no começo da seguinte sem pausa, um corte simples deixa sobrar um pedaço ou come o começo. Exemplo: o "e" do fim de "Porque" colado no "u" de "Uma", que virava "mamãe". A solução é cortar no compasso do quadro e abafar os primeiros ~0,03 s com a opção `abafar_inicio` do `palestra_4k.py`. Depois, confirmar em janelas curtas de transcrição.
