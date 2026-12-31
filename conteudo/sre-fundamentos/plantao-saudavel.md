Plantão é a parte do trabalho em que o sistema interrompe a pessoa. Bem organizado, ensina e é suportável. Mal organizado, faz gente boa ir embora.

## O que precisa existir

**Escala conhecida**, com semanas de antecedência, e alguém de reserva. Se a primeira pessoa não responde em poucos minutos, o aviso segue sozinho para a segunda.

**Turnos possíveis.** Uma semana a cada seis ou oito é razoável. Uma semana sim, outra não, é insustentável. Em equipes pequenas, reduza o que merece acordar alguém antes de apertar a escala.

**Compensação.** Quem passou a madrugada em um incidente descansa no dia seguinte.

**Autoridade.** Quem está de plantão pode voltar uma versão, desligar uma funcionalidade e chamar qualquer pessoa, sem pedir permissão.

## Todo alerta tem um roteiro

O link vai dentro do próprio alerta. Um bom roteiro (*runbook*) cabe em uma tela:

```text
ALERTA: compras falhando acima da meta

O que significa   pessoas não conseguem concluir a compra
Impacto           perda direta de vendas
Primeiro olhar    painel "Compras" > erros por dependência
Se for o banco    1. conexões em uso  2. trocar para a réplica: ./trocar.sh
Se foi publicação 1. ./voltar.sh  2. avisar no canal
Ainda não sei     chamar a equipe de pagamentos após 15 minutos
```

Repare que ele começa pelo impacto e termina com o que fazer quando nada funciona. Não é um texto para estudar: é para seguir com sono.

Se um roteiro é sempre seguido sem precisar decidir nada, ele deveria ser um programa.

## A passagem de turno

Quinze minutos, com três itens:

1. o que aconteceu;
2. o que ainda está aberto ou frágil;
3. o que está previsto, como uma grande campanha ou manutenção.

## Revise os alertas

Uma vez por semana, passe a lista do que tocou:

| Alerta | Vezes | Precisou de ação? | Decisão |
|---|---|---|---|
| ComprasFalhando | 2 | sim, nas duas | manter |
| CPUAlta | 31 | nunca | apagar |
| DiscoCheio | 4 | sim, sempre a mesma | automatizar a limpeza |

Um alerta que tocou dez vezes sem exigir ação deve ser apagado, sem cerimônia. O medo de "e se um dia for importante?" é justamente o que cria a fadiga. Se um dia for, o alerta de sintoma vai pegar.

## A primeira vez

Ninguém deveria começar sozinho. Um bom caminho: primeiro, acompanhar alguém experiente. Depois, inverter, com a pessoa nova conduzindo e a experiente observando. E simular: escolha um incidente antigo, mostre os gráficos e pergunte "o que você faria agora?". Errar no ensaio não custa nada.

## Meça o plantão

Quantas interrupções por turno? Quantas de madrugada? Quantas se repetem? Se os números pioram por três semanas seguidas, isso é um problema de confiabilidade e entra na fila de trabalho com prioridade, como qualquer outro.
