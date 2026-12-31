Alguns incidentes têm data marcada: o disco que enche, o certificado que vence, a cota que acaba. Prevê-los é a automação com o melhor retorno por hora de trabalho.

## A reta de tendência

A regressão linear acha a reta que passa mais perto de todos os pontos:

```text
inclinação = Σ (x − média_x)(y − média_y) ÷ Σ (x − média_x)²
```

No Python 3.10 ou mais novo, já vem pronta:

```python
from statistics import linear_regression

reta = linear_regression(dias, uso)
faltam = (100 - uso[-1]) / reta.slope  # só se a inclinação for positiva
```

E no Prometheus:

```promql
predict_linear(node_filesystem_avail_bytes[6h], 4 * 86400) < 0
```

Lê-se: "pelo ritmo das últimas 6 horas, o espaço livre chega a zero em 4 dias".

## Armadilhas

**Serra.** Um disco com limpeza diária sobe e desce. A reta de 6 horas grita todo dia, às 5 da tarde. Use uma janela que contenha vários ciclos, ou trabalhe com o **máximo de cada dia**.

**Degrau.** Alguém copiou 200 GB. A reta entende como crescimento contínuo. Confirme se o ritmo se mantém nas últimas horas.

**Crescimento que acelera.** Se o uso dobra a cada mês, a reta sempre erra para menos. Aplique a regressão sobre o **logaritmo** do valor.

**Inclinação zero ou negativa.** Não há data de fim. Trate antes de dividir.

## Diga a incerteza

"Acaba em 10 dias" soa exato e não é. Calcule com a janela de 7 dias e com a de 30, e mostre a faixa: "entre 8 e 15 dias". Se as duas discordam muito, o próprio desacordo é informação: o ritmo mudou.

## Aja no tempo certo

| Faltam | Ação |
|---|---|
| mais de 30 dias | nada, só no relatório |
| 7 a 30 dias | tarefa para o time |
| 1 a 7 dias | aviso no canal |
| menos de 1 dia | plantão |

Acordar alguém por algo que acaba em 10 dias queima a confiança no alerta.

## Cheque-se

Guarde cada previsão com a data. Um mês depois, compare com o que aconteceu:

```text
erro médio = média de |previsto − real|
```

Uma previsão que nunca é conferida é só uma opinião com casas decimais.

## Além do disco

A mesma conta serve para conexões do banco, números de identificação de tabelas, endereços IP de uma rede, cotas da nuvem e gasto do mês. Faça uma lista de tudo o que tem **teto** no seu sistema. Costuma ser maior do que se imagina, e quase nada nela tem alerta.
