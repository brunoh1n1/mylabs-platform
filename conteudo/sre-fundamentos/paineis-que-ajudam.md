Um bom painel responde a uma pergunta. Um ruim mostra tudo o que era possível medir.

## Comece pela pergunta

| Painel | Pergunta | Quem usa |
|---|---|---|
| visão do serviço | quem usa está bem? | plantão |
| diagnóstico | onde está o problema? | plantão, durante o incidente |
| capacidade | quando vai faltar? | planejamento |
| negócio | estamos vendendo? | todos |

Misturar os quatro em uma tela cria um painel que não serve para ninguém.

## A tela do plantão

De cima para baixo, do sintoma para a causa:

1. **Situação da meta:** quanto resta do orçamento e a que velocidade está sendo gasto.
2. **Pedidos, erros e duração**, no mesmo eixo de tempo.
3. **Dependências:** banco, fila, serviços externos.
4. **Recursos:** memória, processador, disco, conexões.

Marque no gráfico as publicações e mudanças de configuração, com uma linha vertical. É o recurso mais barato e mais útil que existe.

## Regras de leitura

- **Título em forma de resposta:** "Pedidos com erro, por rota" é melhor que "http_errors_5xx".
- **Unidade sempre.** 300 o quê?
- **Eixo começando do zero** para quantidades. Cortar o eixo transforma uma variação de 1% em um penhasco.
- **Linha da meta** desenhada, para saber se o valor é bom.
- **No máximo umas cinco linhas por gráfico.** Além disso, mostre só as piores.
- Vermelho apenas para o que está errado.

## Comparar com ontem

Um valor isolado diz pouco. "1.200 pedidos por minuto" é muito ou pouco? Sobreponha a semana anterior, em cinza. A segunda-feira se compara com a segunda-feira, e não com o domingo.

```promql
sum(rate(http_requests_total[5m]))
sum(rate(http_requests_total[5m] offset 7d))
```

## Sem dados não é zero

"Sem dados" pode significar que não houve erros ou que a coleta quebrou. São situações opostas, com a mesma aparência. Tenha um alerta específico para o silêncio: se um serviço que sempre envia métricas parou de enviar, isso é um problema.

## Painel é código

Guarde a definição no Git, com revisão. Um painel editado direto na tela se perde na primeira reinstalação, e ninguém lembra por que aquela consulta tinha um filtro estranho.

E apague os que ninguém abre. Trezentos painéis abandonados fazem a pessoa de plantão gastar os primeiros cinco minutos do incidente procurando o certo.

## O teste das três da manhã

Mostre o painel a alguém que não participou da criação e pergunte: "o serviço está bem?". Se a resposta não vier em dez segundos, simplifique. É nessa condição, com sono e pressa, que ele será usado.
