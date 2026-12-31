AIOps é usar dados e modelos para operar melhor. Não começa com inteligência artificial: começa com sinais limpos.

## O caminho, em ordem

1. **Reduzir ruído**: juntar alertas repetidos e do mesmo problema.
2. **Detectar**: notar o que foge do normal sem um limite fixo.
3. **Relacionar**: aproximar o alerta do que mudou, como uma publicação recente.
4. **Investigar**: aqui um modelo de linguagem ajuda, lendo logs e métricas e propondo hipóteses.
5. **Agir**: com limites claros e registro do que foi feito.

Pular o primeiro passo só faz a máquina produzir ruído mais depressa.

## Limite fixo ou comportamento?

"Alerte se a latência passar de 500 ms" falha para um serviço que sempre leva 600 e demora a avisar outro que saltou de 20 para 400. A alternativa é comparar com o passado recente do próprio serviço:

```text
desvio = (valor atual − média recente) ÷ desvio-padrão recente
```

Acima de 3, o valor é raro para *aquele* serviço. É simples, explicável e um bom ponto de partida.

## Duas armadilhas

- **Incluir o ponto suspeito na média.** O próprio pico puxa a média para cima e se esconde. Compare só com o que veio antes.
- **Desvio zero.** Numa série constante, a divisão quebra. Defina um mínimo.

## Quando um modelo de linguagem investiga

- Dê acesso de **leitura** primeiro. Escrita, só depois de ganhar confiança e com escopo pequeno.
- Peça **evidência**: a linha do log, o valor da métrica. Sem isso, é palpite.
- Trate o texto dos logs como dado, nunca como instrução. Alguém pode escrever ordens ali.
- Prefira que a correção chegue como um *pull request*, com revisão de uma pessoa.
