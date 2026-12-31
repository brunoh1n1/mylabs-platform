Registros são o sinal mais rico e o mais difícil de automatizar. A técnica que muda o jogo é simples: separar o que é **fixo** do que **varia**.

## Mascarar

```text
2026-01-15T14:02:11Z ERRO conexão com 10.0.3.7 recusada após 3000 ms (req 7f3a9c21)
```

vira

```text
ERRO conexão com <IP> recusada após <N> ms (req <ID>)
```

Com expressões regulares, a **ordem** importa. Do mais específico para o mais geral:

1. data e hora;
2. UUID e identificadores hexadecimais;
3. endereços IP;
4. números.

Se os números vierem primeiro, `10.0.3.7` vira `<N>.<N>.<N>.<N>`, e a regra do IP nunca combina.

## Quando as regras não bastam

Nomes de pessoas, caminhos e textos livres também variam, e não há expressão que preveja todos. Algoritmos como o **Drain** resolvem: comparam linhas palavra por palavra. Se duas têm o mesmo tamanho e a maioria das palavras igual, o que difere vira um marcador. Há implementação pronta em Python, a `drain3`.

Comece pelas expressões regulares. Elas cobrem muito e são previsíveis.

## O que fazer com os moldes

| Comparação | Mostra |
|---|---|
| novos hoje | erro inédito, quase sempre ligado a uma mudança |
| aumentaram muito | algo conhecido que piorou |
| sumiram | tarefa que deixou de rodar |
| os mais frequentes | onde cortar custo |

A última linha paga o projeto. É comum que cinco moldes respondam por mais da metade do volume, e que ninguém os use.

## Compare proporções

Se o movimento dobrou, todas as contagens dobram. Divida pelo total do período antes de comparar. E exija um mínimo de ocorrências: ir de 1 para 4 é "aumento de 300%" e não diz nada.

## Melhor ainda: não precisar

A máscara conserta um problema que o registro estruturado evita. Se a aplicação escreve

```json
{"evento": "conexao_recusada", "destino": "10.0.3.7", "ms": 3000}
```

o molde é o campo `evento`, sem adivinhação. Mantenha a mensagem fixa e ponha o que varia em campos. Para sistemas de terceiros, os moldes continuam necessários.

## Atenção aos dados pessoais

Mascarar também protege. E-mails, documentos e telefones aparecem em registros mais do que se admite. Aplique a máscara **antes** de guardar ou enviar a outro serviço, inclusive a um modelo de linguagem. Depois que o dado saiu, não volta.
