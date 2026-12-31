Em muitas empresas, a operação é medida pelo silêncio: se ninguém reclamou, foi um bom mês. O problema é que o silêncio não diz se o sistema está saudável ou por um fio.

SRE, *Site Reliability Engineering*, nasceu no Google no começo dos anos 2000, com uma pergunta: o que acontece quando se pede a engenheiros de software que cuidem da operação? Eles não aguentam repetir a mesma tarefa manual e a transformam em programa.

## Os princípios

1. **Risco é uma escolha.** Nenhum sistema é perfeito, então decida quanto de falha é aceitável.
2. **Metas de nível de serviço.** Essa decisão vira um número, medido do ponto de vista de quem usa.
3. **Menos trabalho repetitivo.** Tarefas manuais que crescem junto com o sistema precisam ser eliminadas.
4. **Monitoração que chama só quando importa.**
5. **Automação** de publicações, recuperação e capacidade.
6. **Simplicidade.** Cada componente a mais é um componente que pode falhar.

## Trabalho repetitivo tem nome

O termo em inglês é *toil*: trabalho manual, repetido, automatizável, sem valor duradouro e que aumenta conforme o serviço cresce. Reiniciar um processo toda terça é *toil*. Escrever o conserto definitivo não é.

A regra prática das equipes de SRE é limitar esse trabalho a **metade do tempo**. Se passa disso, ninguém tem espaço para melhorar nada, e a situação só piora. Meça durante duas semanas: anote cada interrupção e quanto tempo levou. A lista costuma surpreender.

## SRE e DevOps

Não são concorrentes. DevOps descreve uma cultura: responsabilidade compartilhada, entregas pequenas, automação. SRE é uma forma concreta de colocá-la em prática, com metas numéricas e regras para decidir.

## Quem define a meta

Não é a operação sozinha. Uma boa conversa reúne três lados:

| Quem | Traz |
|---|---|
| produto | o que as pessoas toleram e o que as faz desistir |
| desenvolvimento | o que é possível com o sistema atual |
| operação | o histórico real e o custo de melhorar |

Se há dúvida, comece pelo que o sistema **já entrega** hoje e ajuste depois. Uma meta imperfeita em uso ensina mais que uma perfeita em discussão.

## O que fazer quando a meta estoura

Combine **antes**, por escrito. Um exemplo de acordo:

- restam mais de 50% do orçamento: ritmo normal;
- restam menos de 25%: mudanças arriscadas exigem aprovação;
- acabou: só entram correções até a janela se recuperar.

Sem esse acordo, a meta é decoração. Com ele, a discussão "publicar ou estabilizar?" deixa de depender de quem fala mais alto.

## Onde começar

Escolha **um** serviço, aquele que mais dói quando para. Defina uma medida e uma meta. Acompanhe por um mês. Só então vá para o segundo.
