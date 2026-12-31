Um projeto de AIOps precisa se pagar e precisa ser usado. São dois problemas diferentes.

## A conta

```text
custo por análise = entrada × preço da entrada + saída × preço da saída
custo mensal      = custo por análise × análises por mês
```

Os preços são dados por milhão de *tokens*. A saída costuma custar algumas vezes mais que a entrada. Consulte a tabela atual do provedor, porque ela muda.

Onde se economiza, em ordem de impacto:

1. **chamar menos**: agrupe os alertas antes;
2. **enviar menos**: só os moldes que mudaram, e não o registro inteiro;
3. **reaproveitar**: a mesma pergunta não precisa de nova resposta, e muitos provedores cobram menos por trechos repetidos no início do pedido;
4. **modelo menor** para tarefas simples, e o maior só quando o menor não basta.

O item 4 exige medir. Rode os seus casos nos dois e compare.

## O ganho

Compare com o que existia antes:

- tempo até entender o problema;
- alertas por plantão;
- parte dos incidentes em que a análise estava certa **e** chegou antes da pessoa.

Se a análise leva 3 minutos e a pessoa descobre em 2, ela não ajudou, por melhor que seja o texto.

## Confiança se constrói

| Etapa | O que faz | Sai quando |
|---|---|---|
| sombra | analisa e **não** mostra | as medidas são boas por um mês |
| sugestão | mostra ao plantão, com evidência | o time diz que ajuda |
| ação com aprovação | propõe e espera | as aprovações viram rotina |
| automático | age no que é pequeno | nunca deixa de ser medido |

O modo **sombra** é subestimado. Custa pouco, não atrapalha ninguém e gera os casos de avaliação que você precisa.

## O perigo de confiar demais

Depois de cinquenta acertos, ninguém mais confere o quinquagésimo primeiro. Reduza o efeito:

- mostre a **evidência** antes da conclusão;
- diga o que **não** foi verificado;
- de tempos em tempos, faça um plantão sem a ferramenta, para o time não perder a prática.

## A qualidade cai sozinha

Você não mudou nada e piorou. Pode ser que o provedor tenha trocado a versão do modelo, que o formato dos registros mudou ou que surgiu um serviço novo. Fixe a versão do modelo quando possível e rode a avaliação **toda semana**, mesmo sem mudanças.

## Quando desistir

Se, depois de três meses, a precisão não chega ao que o time aceita, desligue e aproveite o que ficou: os nomes padronizados, o mapa de dependências, o registro de mudanças e os roteiros. Muitas vezes, eles já resolveram a maior parte do problema.
