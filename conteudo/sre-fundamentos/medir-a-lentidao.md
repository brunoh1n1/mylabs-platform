A latência não é um número, é uma distribuição. Resumi-la a uma média joga fora exatamente a parte que importa.

## Como calcular um percentil

Pelo método mais simples, o da posição:

1. ordene os valores;
2. a posição é `n × p ÷ 100`, arredondada **para cima**;
3. pegue o valor dessa posição.

Com 200 valores, o p95 está na posição 190. Em uma linha de `awk`:

```bash
sort -n tempos.txt | awk '{v[NR] = $1} END {i = NR * 0.95; p = int(i); if (p < i) p++; print v[p]}'
```

Existem outros métodos, que fazem uma média entre vizinhos. Com muitos dados, a diferença é irrelevante. Com vinte valores, o p99 não significa nada em método nenhum.

## Qual olhar

- **p50**, a mediana: a experiência típica.
- **p95**: o que uma parte relevante das pessoas enfrenta.
- **p99**: onde aparecem problemas de infraestrutura, como pausas, filas e disco.
- **máximo**: útil para investigar, péssimo para alertar.

Se o p50 está bom e o p99 é cem vezes pior, algo acontece só às vezes: um cache que expira, uma trava disputada, um servidor doente entre dez.

Se **todos** subiram juntos, o sistema inteiro ficou lento, por excesso de carga ou por uma dependência.

## Meta de latência

Em vez de "o p95 deve ser menor que 300 ms", prefira escrever como proporção:

> 95% dos pedidos respondidos em menos de 300 ms.

É a mesma coisa, mas agora existe um **orçamento**: 5% podem passar do limite. Tudo o que você aprendeu sobre orçamento de erro vale aqui, com a mesma conta.

## Histogramas

Guardar a duração de cada pedido é caro. O histograma guarda só contagens por faixa:

```text
duracao_bucket{le="0.1"}   8420
duracao_bucket{le="0.3"}   9610
duracao_bucket{le="1"}     9930
duracao_bucket{le="+Inf"}  10000
```

Lendo: 96,1% em até 300 ms. A proporção para a meta sai **exata**, desde que exista uma faixa bem no valor da meta. Lembre-se disso ao escolher as faixas.

Já o percentil é **estimado** dentro da faixa:

```promql
histogram_quantile(0.95, sum by (le) (rate(duracao_bucket[5m])))
```

O `sum by (le)` junta todos os servidores antes do cálculo, que é a ordem correta.

## A omissão coordenada

Um testador envia um pedido, espera a resposta e envia o próximo. O servidor trava por 10 segundos. O testador registra **um** pedido lento, quando na vida real centenas de pessoas teriam chegado naquele intervalo e esperado. O resultado do teste sai muito melhor que a realidade.

Em testes de carga, use ferramentas que enviam em ritmo constante, sem esperar a resposta anterior. É uma opção em quase todas, e raramente é a padrão.
