"O sistema precisa ser estável" não ajuda a decidir nada. SRE troca a frase por números combinados entre quem opera e quem usa.

## Três siglas

- **SLI** é a medida. Exemplo: a proporção de requisições respondidas sem erro.
- **SLO** é a meta para essa medida num período. Exemplo: 99,9% em 30 dias.
- **SLA** é o contrato com o cliente, com consequência se for descumprido. Costuma ser mais folgado que o SLO.

Meça do ponto de vista de quem usa. CPU a 90% não é um problema se as páginas abrem rápido.

## O orçamento de erro

Se a meta é 99,9%, então 0,1% pode falhar. Esse 0,1% é o **orçamento de erro**:

```text
requisições no mês       1.000.000
SLO                      99,9%
falhas permitidas        1.000
falhas até agora         250
orçamento restante       75%
```

Ele transforma opinião em decisão:

- **Sobra orçamento?** Dá para publicar mais e arriscar mais.
- **Acabou?** A prioridade passa a ser estabilidade até a meta se recuperar.

## Por que não 100%

Cada nove a mais custa muito mais que o anterior, e a pessoa do outro lado usa um celular e uma rede que falham mais que isso.

| SLO em 30 dias | Tempo fora do ar permitido |
|---|---|
| 99% | cerca de 7 h 12 min |
| 99,9% | cerca de 43 min |
| 99,99% | cerca de 4 min |

## Alerte pelo consumo

Um pico de erros de um minuto raramente merece acordar alguém. O que importa é a **velocidade** com que o orçamento está sendo gasto. Se, no ritmo atual, ele acaba em horas, é urgente. Se acaba em semanas, é uma tarefa para o horário comercial.
