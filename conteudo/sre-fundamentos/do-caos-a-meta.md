Você chegou a uma equipe sem metas, com alertas demais e incidentes que se repetem. Por onde começar? Este é um plano de noventa dias.

## Dias 1 a 30: enxergar

- Liste os serviços e quem responde por cada um. É comum descobrir algum sem dono.
- Escolha **um**, o que mais dói.
- Meça pedidos, erros e duração no ponto mais próximo de quem usa.
- Conte interrupções e incidentes dos últimos três meses.

Não mude nada ainda. Sem a medida de antes, você não consegue mostrar a melhora de depois.

## Dias 31 a 60: combinar

- Defina uma medida e uma meta com produto e desenvolvimento.
- Escreva em meia página o que acontece se a meta estourar.
- Troque os alertas de causa por **um** alerta de consumo do orçamento.
- Apague os alertas que ninguém atendeu no último mês.

A equipe vai estranhar o silêncio. É esperado.

## Dias 61 a 90: melhorar

- Agrupe os incidentes por causa. Ataque a maior.
- Garanta a volta em um comando e teste-a.
- Escreva o roteiro dos três alertas mais comuns.
- Faça uma simulação.

## Como mostrar o resultado

Fale a língua de quem decide:

| Em vez de | Diga |
|---|---|
| "reduzimos o p99" | "as compras lentas caíram de 1 em 20 para 1 em 200" |
| "migramos o banco" | "a parada de toda segunda acabou" |
| "implantamos SLO" | "agora sabemos quando dá para lançar mais rápido" |

## O documento de meta

Um modelo que cabe em uma página:

```text
Serviço      rastreamento de pacotes
Quem usa     clientes, pelo site e pelo aplicativo
Medida       respostas sem erro 5xx em menos de 500 ms ÷ total
Onde         no balanceador
Meta         99,5% em 30 dias
Se estourar  só correções entram até a janela se recuperar
Dono         equipe de logística
Revisão      a cada 3 meses
```

## Erros de quem está começando

- **Metas para tudo.** Vinte metas significam nenhuma. Comece com uma ou duas por serviço.
- **Meta copiada.** 99,99% porque a empresa famosa usa. O seu usuário precisa disso?
- **Meta sem consequência.** Vira enfeite de painel.
- **Medir só o que é fácil.** A CPU está sempre à mão e quase nunca é a resposta.
- **Virar a equipe que diz não.** O orçamento de erro também serve para dizer "sim, pode arriscar, temos folga".

## Para onde ir depois

Os livros de SRE publicados pelo Google podem ser lidos de graça na internet, em inglês, e valem o tempo. Depois, leia análises públicas de incidentes: várias empresas divulgam as suas. Cada uma é uma aula que alguém já pagou caro para você.
