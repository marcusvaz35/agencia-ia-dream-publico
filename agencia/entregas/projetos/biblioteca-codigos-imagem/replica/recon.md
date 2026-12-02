# Recon map: Códigos para imagens no ChatGPT (web)

Scope: página de isca com biblioteca de códigos de imagem (busca, filtros, copiar).
For: uso do CEO e, se ele decidir, isca de leads com a marca dele.
Date: 2026-11-23

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | página pública | https://www.sowsales.com.br/xquads/codigossecretos | lida sem token e sem preencher o formulário |

O link enviado pelo CEO trazia um token de acesso. Ele não foi usado nem guardado aqui. A área liberada e os 50 códigos originais não foram vistos.

## Core loop

Escolher um efeito, copiar o texto pronto e completar com o próprio produto, pessoa ou ideia no ChatGPT.

## Screens

| ID | screen | route / how to reach | purpose | key components | states seen |
| --- | --- | --- | --- | --- | --- |
| S01 | Topo | início da página | promessa e exemplo de código | selo, título, subtítulo, linha de código | preenchido |
| S02 | Como usar | rolagem | ensinar em 3 passos | 3 cartões numerados, aviso "Importante" | preenchido |
| S03 | Formulário de liberação | rolagem | capturar o lead | nome, e-mail, telefone, área, faturamento, botão | vazio |
| S04 | Biblioteca liberada | depois do formulário | buscar, filtrar e copiar | busca, filtros, lista de códigos (citados no texto) | não visto |
| S05 | Oferta | rolagem | vender curso de terceiro | selo, título, texto, botão externo | preenchido |
| S06 | Rodapé | fim da página | assinatura do autor | "Feito por" | preenchido |

## Flows

```
F01 Visitante libera os códigos
    S01 -> S02 -> S03 -> S04
    happy path clicks: 7 (5 campos, enviar, copiar)
    edge: e-mail inválido, campo vazio, envio falha (não testados)

F02 Visitante usa um código
    S04 buscar ou filtrar -> copiar -> colar no ChatGPT -> completar
    happy path clicks: 2
    edge: busca sem resultado, cópia bloqueada pelo navegador
```

## Components

| component | variants | states | used on |
| --- | --- | --- | --- |
| Botão | principal, oferta | padrão, foco | S03, S05 |
| Cartão | passo, seção | padrão | S02, S03, S05 |
| Selo | verde, laranja | padrão | S01, S05 |
| Campo | texto, e-mail, telefone, seleção | vazio, foco | S03 |
| Linha de código | exemplo | padrão | S01 |

## Inferred data model

```
Lead    nome, email, telefone, area, faturamento_faixa, criado_em
        evidence: S03
        confidence: high

Codigo  id, comando, titulo, categoria, descricao, texto
        evidence: S01, S02, texto de S03 sobre busca e filtros
        confidence: medium (S04 não foi visto)
```

Relationships: nenhuma necessária. Lead e Codigo são independentes.

## Feature matrix

See `features.csv`. Must: 8, should: 3, could: 3, skip: 3.

## Out of scope (cannot or should not be cloned)

- Os 50 códigos originais: são conteúdo do autor. A versão própria usa textos escritos do zero.
- Marca Xquads, assinatura @rafa.grandi e oferta do curso de terceiro.
- Dados e leads do site original.

## Size

Screens 6, flows 2, entities 2. Hard parts: escrever 54 códigos próprios úteis, captura de leads com LGPD (só se o CEO pedir), hospedagem pública. Size: S.
