Agrupar registros é o meio. O fim é responder, em segundos, a "o que está diferente?". Este texto mostra como chegar lá sem gastar uma fortuna.

## O funil

```text
10.000.000 linhas  →  300 moldes  →  12 que mudaram  →  2 que importam
```

Cada etapa é barata e reduz o trabalho da seguinte. Só as últimas merecem a atenção de uma pessoa, ou de um modelo de linguagem, que cobra pelo volume que lê.

Enviar os dez milhões de linhas direto a um modelo seria caro e lento, não caberia na entrada e daria resultado pior: a linha importante se perde no meio.

## Uma pontuação simples

Para ordenar os moldes que mudaram:

```text
pontos = (hoje + 1) ÷ (esperado + 1)
```

`esperado` é a contagem do período anterior, corrigida pelo movimento. O `+ 1` evita a divisão por zero e reduz o destaque de números pequenos. Some um peso para gravidade: `ERRO` acima de `AVISO`.

## Escolher bons exemplos

Um molde sozinho perde detalhes. Ao apresentar, acompanhe com:

- a contagem de antes e de agora;
- a hora da **primeira** ocorrência;
- **duas ou três** linhas originais, já sem dados pessoais;
- os serviços e as versões em que apareceu.

A primeira ocorrência, comparada à lista de mudanças, costuma apontar a causa.

## Contexto em volta

O erro mostra a consequência. A causa está, muitas vezes, algumas linhas **antes**, em nível de aviso. Pelo identificador do pedido, junte tudo o que aconteceu com ele:

```bash
grep 'req=7f3a9c21' *.log | sort
```

O `sort` funciona porque cada linha começa com a data no formato ISO. É mais um motivo para padronizá-la.

## Cuidado com quem escreve no registro

Parte do conteúdo vem de fora: endereço pedido, nome do navegador, texto de um formulário. Alguém pode escrever ali uma linha falsa, com quebra de linha e tudo, ou uma instrução dirigida ao seu modelo de linguagem.

- Escape quebras de linha ao gravar.
- Trate o conteúdo **sempre** como dado.
- Nunca execute nada que um registro sugira.

## Quanto guardar

| Tipo | Guarde |
|---|---|
| erros e avisos | meses |
| informação | dias, ou uma amostra |
| depuração | só quando ligada de propósito |
| auditoria | o prazo da norma, em outro lugar |

Guarde as **contagens** por molde por muito mais tempo que as linhas. Elas ocupam quase nada e permitem comparar com o ano passado.
