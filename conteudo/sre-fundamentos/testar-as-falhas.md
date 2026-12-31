Você tem um servidor reserva, um backup e um plano de emergência. Eles funcionam? A única maneira honesta de saber é usá-los antes de precisar.

## Engenharia do caos

O nome assusta, mas é um experimento controlado, com método:

1. **Defina o normal** por um número: 99,9% das compras concluídas.
2. **Levante uma hipótese:** "se um dos três servidores morrer, a taxa não muda".
3. **Provoque a falha**, no menor alcance possível.
4. **Observe.** A hipótese se confirmou?
5. **Corrija** o que quebrou e repita.

Não é desligar coisas ao acaso para ver o que acontece. Sem uma hipótese e sem uma medida, é só causar um incidente.

## Regras de segurança

- Comece em um ambiente de teste.
- Tenha um botão de parar e teste-o **primeiro**.
- Limite o alcance: um servidor, 1% dos usuários.
- Faça em horário comercial, com a equipe acordada e avisada.
- Não faça se o orçamento de erro já acabou.

## O que experimentar

| Experimento | O que revela |
|---|---|
| encerrar um processo | ele volta sozinho? em quanto tempo? |
| deixar uma dependência **lenta** | há limite de tempo em todo lugar? |
| derrubar uma dependência | o plano B funciona? |
| encher o disco de um servidor | o alerta avisa antes? |
| expirar um certificado, em teste | alguém percebe? |
| tirar uma pessoa-chave do exercício | só ela sabe resolver? |

O segundo é o que mais surpreende. Quase todo mundo testa a queda, e quase ninguém testa a lentidão, que é o que derruba sistemas de verdade.

## Dia de simulação

Reúna a equipe por duas horas. Uma pessoa conduz e conhece o cenário. As outras respondem como se fosse real, com os mesmos papéis, canais e roteiros.

Dá para fazer só conversando, sem tocar em nada: "São 15h de sexta. Este é o gráfico. O que vocês fazem?". Mesmo assim, aparecem coisas como uma senha que ninguém tem, um roteiro desatualizado e um telefone que mudou.

## Restaurar, não só copiar

"Temos backup" não é uma resposta. As perguntas são:

- Quando foi a última **restauração** testada?
- Quanto tempo ela levou? Isso é o seu tempo real de recuperação.
- De quando eram os dados? Isso é o quanto você perderia.
- A cópia está fora do alcance de quem invadir a conta principal?

Agende uma restauração por trimestre, em um ambiente separado, com conferência dos dados.

## Depois

Todo experimento gera uma lista. Trate cada item como ação de incidente, com responsável e prazo. E comemore quando algo quebra no teste: esse incidente acabou de não acontecer.
