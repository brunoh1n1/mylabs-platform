Uma equipe que passa o dia executando pedidos manuais não tem tempo para eliminá-los. É uma armadilha, e sair dela exige método.

## Como reconhecer

O trabalho repetitivo é manual, volta sempre, poderia ser feito por um programa, não melhora nada de forma duradoura e **cresce junto com o sistema**. O último ponto é o mais perigoso: dobrou o número de clientes, dobrou o trabalho.

Não confunda com tarefas chatas. Escrever documentação pode ser chato, mas deixa valor. Reuniões são outro problema.

## Meça antes

Por duas semanas, cada pessoa anota as interrupções:

| Tarefa | Vezes por mês | Minutos cada | Total |
|---|---|---|---|
| criar acesso | 40 | 15 | 10 h |
| limpar disco | 12 | 20 | 4 h |
| reprocessar pedido | 6 | 45 | 4,5 h |
| gerar relatório | 4 | 10 | 40 min |

A primeira linha é a candidata óbvia, e ninguém tinha percebido, porque cada pedido "leva só quinze minutinhos".

## A conta

Automatizar vale a pena se o tempo economizado em um ou dois anos supera o de construir **e manter**. Some também o que não aparece na conta: menos erros, resposta imediata a quem pede e menos interrupções. Uma interrupção de cinco minutos custa bem mais que cinco minutos de concentração.

## Elimine antes de automatizar

Em ordem de preferência:

1. **Eliminar.** Precisa mesmo existir? O relatório de quatro vezes por mês é lido por alguém?
2. **Corrigir a causa.** Limpar o disco doze vezes por mês é sintoma. Faltam rotação e um tempo de retenção.
3. **Autoatendimento.** Quem precisa do acesso faz o pedido em um formulário, e a regra aprova.
4. **Automatizar** o que sobrou.

## Os degraus da automação

1. um roteiro escrito;
2. um script que a pessoa executa;
3. um script que a pessoa **aprova**, com o resultado do ensaio na tela;
4. o sistema age sozinho e avisa;
5. o sistema não precisa mais daquela ação.

Suba um degrau de cada vez. Entre o terceiro e o quarto, use a experiência: se a pessoa aprovou cinquenta vezes sem recusar nenhuma, pode liberar.

## Autocorreção com limites

Um programa que reinicia serviços sozinho pode esconder um vazamento de memória por meses ou reiniciar mil servidores de uma vez por causa de uma medição errada. Proteções obrigatórias:

- um **limite de vezes**, e depois disso ele chama uma pessoa;
- um registro de cada ação, revisado toda semana;
- um limite de alcance: nunca mais que uma pequena parte dos servidores ao mesmo tempo;
- um botão de desligar, conhecido por todos.

Se o programa agiu dez vezes na semana, ele não resolveu o problema. Ele está mostrando onde o problema está.
