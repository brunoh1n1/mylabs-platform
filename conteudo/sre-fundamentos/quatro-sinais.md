Um painel com sessenta gráficos não responde "está tudo bem?". Quatro sinais, medidos no lugar certo, respondem.

## Latência

Quanto demora para responder. Separe os pedidos que deram certo dos que falharam: um erro imediato leva 2 ms e puxa a média para baixo, fazendo o sistema parecer mais rápido no exato momento em que está quebrado.

## Tráfego

A demanda: pedidos por segundo, mensagens por minuto, vídeos simultâneos. Serve de contexto para todo o resto. Cem erros em cem pedidos é um desastre, em um milhão é ruído. E uma **queda** repentina no tráfego costuma ser a primeira pista de que as pessoas nem conseguem chegar.

## Erros

A proporção de pedidos que falham. Inclua os que parecem dar certo: uma resposta 200 com a lista vazia por engano é um erro, só que silencioso.

## Saturação

Quão cheio está o recurso mais limitado: memória, disco, conexões do banco, fila. É o único dos quatro que avisa **antes**. Um disco a 85% que cresce 2% por dia dá uma semana para agir com calma.

## Duas receitas prontas

**RED**, para serviços que atendem pedidos: *Rate* (pedidos por segundo), *Errors* e *Duration*.

**USE**, para recursos como disco e processador: *Utilization*, *Saturation* e *Errors*.

Use RED para saber se quem usa está sofrendo, e USE para descobrir por quê.

## Os tipos de métrica

| Tipo | Comportamento | Exemplo |
|---|---|---|
| contador | só sobe, zera ao reiniciar | pedidos atendidos |
| medidor | sobe e desce | memória em uso, tamanho da fila |
| histograma | conta por faixa de valor | duração dos pedidos |

Por que contar o total, e não publicar "pedidos por segundo" pronto? Porque o monitor lê o valor a cada 15 ou 30 segundos. Se você publica a velocidade, tudo o que aconteceu entre duas leituras se perde. Com um contador, a diferença entre duas leituras inclui todos os pedidos.

## O formato do Prometheus

```text
# HELP http_requests_total Pedidos atendidos
# TYPE http_requests_total counter
http_requests_total{rota="/itens",code="200"} 1042
http_requests_total{rota="/itens",code="500"} 7
```

É texto simples, em um endereço que por costume é `/metrics`. O monitor busca, e o serviço não precisa saber quem lê.

E as consultas em PromQL, a linguagem do Prometheus:

```promql
# pedidos por segundo, na média dos últimos 5 minutos
sum(rate(http_requests_total[5m]))

# proporção de erros
sum(rate(http_requests_total{code=~"5.."}[5m]))
  / sum(rate(http_requests_total[5m]))
```

O `rate` calcula a velocidade a partir do contador e entende quando ele zera por um reinício.

## Meça perto de quem usa

O serviço diz que respondeu tudo em 20 ms. A pessoa esperou 8 segundos, porque a fila estava no balanceador, antes de o serviço ver o pedido. Meça no ponto mais externo que conseguir e complemente com um teste automático que acessa o site de fora, como um cliente faria.
