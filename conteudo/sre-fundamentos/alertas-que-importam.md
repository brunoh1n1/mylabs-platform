Cada alerta é uma interrupção na vida de alguém. Trate-os como algo caro.

## A fadiga

Uma pessoa que recebe cinquenta avisos por turno aprende a silenciá-los sem ler. Um dia, o quinquagésimo primeiro é o que importa. O excesso de alertas não é só desagradável: ele **causa** incidentes maiores.

Uma referência usada por equipes de SRE é de, no máximo, dois incidentes por turno de 12 horas. Acima disso, não há tempo para investigar direito nem para corrigir a causa.

## As três perguntas

1. **Alguém está sendo afetado**, ou será em pouco tempo?
2. **Precisa ser agora**, ou pode esperar o horário comercial?
3. **Há algo que a pessoa possa fazer?**

Três respostas "sim" e o alerta chama alguém. Se só a segunda é "não", ele vira uma tarefa. Se a terceira é "não", para que acordar alguém?

## Sintoma antes de causa

Há centenas de causas possíveis e poucos sintomas. Um alerta de "compras falhando" pega todas as causas, inclusive as que ninguém imaginou. Cem alertas de causa pegam cem situações conhecidas e, em um incidente real, disparam todos juntos.

A exceção é a saturação previsível: disco que enche amanhã, certificado que vence em dez dias. Ninguém sofre ainda, mas vai sofrer, e há o que fazer.

## A velocidade de consumo

Um limite fixo, como "erros acima de 1%", ignora a duração. A velocidade de consumo (*burn rate*) considera a meta:

```text
velocidade = proporção de erros ÷ proporção permitida
```

Com uma meta de 99,9%, o permitido é 0,1%. Se 1,44% dos pedidos falham, a velocidade é 14,4.

| Velocidade | Janela longa | Janela curta | Orçamento gasto | Ação |
|---|---|---|---|---|
| 14,4 | 1 h | 5 min | 2% | chamar alguém |
| 6 | 6 h | 30 min | 5% | chamar alguém |
| 1 | 3 dias | 6 h | 10% | abrir tarefa |

A condição vale para as **duas** janelas ao mesmo tempo. A longa garante que o problema é relevante. A curta garante que ele **ainda está acontecendo**. Sem ela, o alerta continuaria tocando por quase uma hora depois de tudo resolvido.

## Em PromQL

```promql
(
  sum(rate(http_requests_total{code=~"5.."}[1h])) / sum(rate(http_requests_total[1h])) > 14.4 * 0.001
)
and
(
  sum(rate(http_requests_total{code=~"5.."}[5m])) / sum(rate(http_requests_total[5m])) > 14.4 * 0.001
)
```

## Pouco movimento

De madrugada, um serviço recebe dez pedidos por hora. Um falha: 10% de erros, velocidade 100. Vale acordar alguém? Para serviços pequenos, exija também um número mínimo de falhas ou gere tráfego artificial com um teste automático constante.
