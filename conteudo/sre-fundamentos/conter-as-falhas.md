Um sistema com dez dependências, cada uma disponível 99,9% do tempo, funciona por inteiro só 99% do tempo, se precisar de todas ao mesmo tempo. São sete horas por mês. Para fazer melhor, ele precisa sobreviver à falha das partes.

## Limite de tempo

A regra: **toda** chamada de rede tem limite. Para escolher o valor, olhe o p99 da dependência e acrescente uma folga. Se o normal é 200 ms, 1 segundo é generoso. O padrão de muitas bibliotecas é "infinito".

Os limites precisam diminuir ao descer na cadeia. Se o site espera 3 segundos pela API, a API não pode esperar 5 pelo banco: ela trabalharia para uma resposta que ninguém mais aguarda.

## Repetição, com critério

Repetir ajuda em falhas passageiras e **piora** a sobrecarga. Se três camadas tentam 3 vezes cada, um pedido vira 27 no banco, exatamente quando ele menos aguenta.

- Repita em **uma** camada só.
- Só erros passageiros e operações que podem repetir.
- Espera crescente, com variação aleatória.
- Um orçamento: no máximo 10% de pedidos a mais por causa de repetições.

## Disjuntor

O *circuit breaker* tem três estados:

| Estado | Comportamento | Sai quando |
|---|---|---|
| fechado | chama normalmente | N falhas seguidas → aberto |
| aberto | recusa na hora, sem chamar | passou o tempo de espera → meio aberto |
| meio aberto | deixa **uma** passar | deu certo → fechado; falhou → aberto |

## Compartimentos

Navios têm paredes internas para que um furo não os afunde. Em software, separe os recursos: um conjunto de conexões para pagamentos e outro para relatórios. Quando os relatórios travam, consomem só as conexões deles.

## Filas com limite

Uma fila sem limite não absorve sobrecarga: esconde. O pedido espera 90 segundos, a pessoa já desistiu e recarregou a página, e o sistema processa trabalho inútil. Limite o tamanho e recuse o excedente com um 503 imediato. É melhor atender bem 80% que atender mal 100%.

## Funcionar com menos

Classifique cada dependência: sem ela, o que ainda dá para entregar?

- **Essencial:** sem ela, não há o que fazer. Erre rápido, com uma mensagem honesta.
- **Substituível:** use o último valor conhecido ou um padrão.
- **Dispensável:** esconda o pedaço da página.

E teste esses caminhos. Um plano B que nunca rodou costuma falhar junto com o plano A.

## Cuidado com a volta

O serviço voltou, e todos os clientes acumulados chegam ao mesmo tempo. Ele cai de novo. É a manada. Solte o tráfego aos poucos, e aqueça os caches antes de abrir a porta.
