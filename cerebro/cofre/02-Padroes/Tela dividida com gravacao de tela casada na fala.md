---
tipo: padrao
projetos: [Agencia IA Dream]
tags: [video, tela-dividida, gravacao-de-tela, reels]
criado: 2026-11-23
atualizado: 2026-11-24
resumo: Como juntar a fala do Marcus com uma gravação longa de tela, encaixando cada ação na frase certa e sem expor dados da conta
---

# Tela dividida com gravação de tela casada na fala

- 23/11/2026, reel "códigos secretos" de [[Agencia IA Dream]]: fala de 43 s + gravação de 5 min no ChatGPT. Pessoa embaixo, ação em cima, legenda na divisa.
- Mapear na gravação o início da digitação, o envio e a revelação de cada resultado. Acelerar a digitação para terminar na palavra falada e cortar a espera da geração.
- Mostrar só o recorte da caixa de texto e das imagens. Isso tira da tela o nome da conta, a barra do navegador, favoritos e arquivos.
- Resultado final entra como imagem limpa, sem os botões do chat por cima.
- Antes de entregar, rodar `conferir_dados.py` com `--termos` contendo o nome da conta e os favoritos.
- Conferir se os comandos falados existem no material prometido na chamada final.

## 2º caso: portal do franqueado (24/11/2026)
Vídeo do Edu sobre a máquina Cheirin Bão Autosserviço, com 27 s de gravação do portal.
- **Lado do sistema:** a gravação vai do lado para onde a pessoa aponta. Em "esse sistema que está aqui embaixo" o Edu aponta para baixo, então ele ficou em cima, num recorte fixo sem escala, e o sistema embaixo.
- **Escolher o trecho que vende:** o começo do portal ("1 máquina rodando e R$ 411 de comissão") entrou; o resto, com score "atenção", cobrança atrasada e cliente em risco, ficou fora.
- **Print parado em vez da rolagem:**
  - o print é tirado de um quadro do começo, com os nomes borrados;
  - a aproximação vai até a frase que a pessoa cita, com o valor circulado na palavra;
  - fica dentro da zona segura (x 140 a 940, até y 1510).
- **A conta da pessoa** entra em cartões, na metade de baixo, com o aviso "Simulação com a média citada… Não é promessa de ganho." dentro da zona segura.
- **Portão:** o texto da própria gravação (placas, tela da máquina) reprova o portão. Para conferir só as nossas artes, monte as artes sobre fundo preto, com o áudio, e rode o portão nesse arquivo "só texto". No vídeo final valem o volume, o quadro preto e o respiro, mais o `conferir_dados` na janela da tela dividida.
- Script: `entregas/clientes/eduardo-schroeder/videos/2026-11-24-maquina-auto-servico/_CLAUDE/montar.py`.

