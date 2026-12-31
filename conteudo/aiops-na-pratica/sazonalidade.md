Quase toda medida de operação acompanha a vida das pessoas: sobe de manhã, cai à noite, muda no fim de semana. Ignorar isso é a maior fonte de alarmes falsos.

## Três componentes

Uma série pode ser vista como a soma de:

- **tendência**: cresce ou diminui aos poucos;
- **sazonalidade**: o desenho que se repete, por dia ou por semana;
- **resto**: o que sobra. É **nele** que se procuram anomalias.

## Linha de base por horário

A forma mais simples e muito eficaz: para cada hora, a mediana do mesmo horário em dias anteriores.

```python
base = defaultdict(list)
for quando, valor in historico:
    base[(quando.weekday() >= 5, quando.hour)].append(valor)

esperado = {chave: statistics.median(v) for chave, v in base.items()}
```

A chave separa dias úteis de fins de semana. Com quatro semanas de histórico, cada combinação tem ao menos oito valores.

Use a mediana: um incidente na terça passada não deve virar o normal da próxima terça.

## Diferença ou proporção?

Às 3h, o normal é 10 pedidos por segundo. Às 15h, 5.000. Um desvio de 50 é enorme no primeiro caso e invisível no segundo. Compare a **proporção** entre o valor e o esperado, e exija também uma diferença mínima, para que 2 no lugar de 1 não vire "aumento de 100%".

## Feriados e datas especiais

O modelo não sabe que é feriado. Três saídas, da mais simples à mais trabalhosa:

1. um calendário que trata feriados como domingo;
2. um aviso manual para campanhas e eventos;
3. modelos que aceitam datas especiais, como o Prophet.

A segunda resolve muito: quem planeja a campanha registra o evento, e a automação passa a esperar o aumento.

## Mudança de patamar

Depois de uma otimização, a latência cai pela metade, para sempre. Por semanas, a linha de base antiga dirá que está tudo "anormal". Permita **reiniciar** o histórico a partir de uma data, de preferência ligada ao registro de mudanças.

## E os modelos prontos?

Holt-Winters, ARIMA, Prophet e redes neurais fazem o mesmo com mais recursos. Antes de adotá-los, compare com a linha de base simples, nos **seus** dados. É comum o ganho ser pequeno e o custo de explicar, alto. Um detector que ninguém entende é o primeiro a ser silenciado.

No Prometheus, a comparação com a semana anterior cabe em uma linha:

```promql
sum(rate(http_requests_total[5m]))
  / sum(rate(http_requests_total[5m] offset 1w)) < 0.5
```

"Menos da metade do movimento da semana passada, nesta hora" é um dos alertas mais úteis que existem.
