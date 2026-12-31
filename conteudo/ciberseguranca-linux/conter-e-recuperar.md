Um incidente de segurança tem uma diferença essencial em relação a uma queda comum: do outro lado há **alguém**, que reage ao que você faz.

## Antes

O plano precisa existir antes, em papel ou fora da rede que pode estar comprometida:

- quem decide desligar um sistema que dá dinheiro?
- como falar entre si, se o e-mail foi invadido?
- quem são os contatos do provedor, do jurídico, da comunicação?
- onde estão as credenciais de emergência?

## Conter

O objetivo é parar o avanço, sem destruir provas:

| Ação | Quando |
|---|---|
| isolar da rede, mantendo ligado | há suspeita forte em um servidor |
| desativar contas e encerrar sessões | identidade comprometida |
| bloquear destinos de saída | há envio de dados em curso |
| desligar | destruição em andamento, como um sequestro de dados |

Trocar a senha não encerra as sessões abertas nem invalida chaves e tokens. Faça os três.

E o dilema: agir já ou observar para entender? Se há dano em andamento, aja. Se não há, algumas horas de observação evitam cortar um acesso e deixar outros dois.

## Erradicar

Remova o que ficou e, principalmente, **feche a entrada**. Restaurar o servidor com a mesma falha é marcar a próxima invasão para a semana que vem.

Se houve acesso como root, reconstrua. Você pode achar quatro formas de retorno, mas nunca prova que não existe a quinta.

## Recuperar

1. Máquina nova, a partir de uma fonte confiável, já corrigida.
2. Dados de um backup **anterior** à invasão. Por isso a data de início importa tanto.
3. Todas as credenciais que passaram por ali, trocadas: senhas, chaves, tokens, certificados.
4. Vigilância reforçada por algumas semanas. É comum tentarem voltar.

## Sequestro de dados

O *ransomware* cifra tudo e cobra resgate. Hoje, costuma copiar os dados antes e ameaçar publicar. O que decide o resultado aconteceu antes: backups que o invasor **não consegue apagar**.

A regra 3-2-1-1-0 resume: três cópias, dois tipos de armazenamento, uma fora do local, uma **imutável** ou desconectada e zero erros na última restauração testada.

Pagar não garante nada, financia o próximo ataque e pode ter implicações legais. Essa decisão nunca é da equipe técnica sozinha.

## Obrigações

Se dados pessoais foram afetados com risco relevante, a LGPD exige comunicar a ANPD e as pessoas. O regulamento da ANPD fixa **três dias úteis** a partir do conhecimento de que o incidente afetou dados pessoais. Envolva o jurídico e a pessoa encarregada de dados logo no início, e não no fim.

## Depois

A mesma análise sem culpados de qualquer incidente, com uma pergunta a mais: **quanto tempo levou entre a entrada e a descoberta?** Reduzir esse intervalo costuma valer mais que qualquer ferramenta nova.
