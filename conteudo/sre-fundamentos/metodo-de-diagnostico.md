Duas pessoas igualmente experientes enfrentam o mesmo problema. Uma resolve em dez minutos, outra em duas horas. A diferença raramente é conhecimento: é método.

## 1. Defina o problema

"O sistema está lento" não é um problema, é uma queixa. Pergunte:

- O que exatamente acontece? Qual mensagem?
- Com quem? Todos, uma região, um cliente?
- Desde quando?
- O que **continua funcionando**?

A última é a mais valiosa e a mais esquecida. Se a busca funciona e a compra não, tudo o que as duas usam em comum está descartado.

## 2. Reproduza

Um problema que você provoca quando quer está meio resolvido. Anote o comando exato: ele será também a prova de que a correção funcionou.

## 3. Levante hipóteses e tente derrubá-las

Escreva duas ou três. Para cada uma, pergunte: **se isto for verdade, o que mais eu deveria ver?** Se o banco está sobrecarregado, outros sistemas que o usam também estarão lentos. Não estão? Hipótese descartada, em um minuto e sem mexer em nada.

O perigo é o viés de confirmação: quem se convence de que "é a rede" passa uma hora juntando sinais a favor e ignorando os contrários.

## 4. Mude uma coisa por vez

Se você reiniciou o serviço, aumentou a memória e limpou o cache ao mesmo tempo, e funcionou, o que resolveu? Você não sabe, e vai acontecer de novo. Mude uma, observe e desfaça se não adiantou.

## 5. Verifique

Rode o mesmo comando do passo 2. Olhe os gráficos por alguns minutos. E confira que não quebrou outra coisa.

## A bissecção

Um pedido passa por navegador, DNS, balanceador, site, API e banco. Testar em ordem pode exigir seis testes. Testando sempre no meio, bastam dois ou três.

A mesma ideia vale para o tempo: funcionava na versão 40 e quebrou na 56? Teste a 48. Para commits, o `git bisect` faz isso sozinho.

## Pistas comuns

| Sintoma | Suspeite de |
|---|---|
| parou de repente, para todos | mudança recente, certificado, DNS |
| piora devagar, melhora ao reiniciar | vazamento de memória ou de conexões |
| um a cada N pedidos falha | um servidor doente entre N |
| falha sempre após 30 ou 60 segundos | limite de tempo em algum ponto |
| todo dia na mesma hora | tarefa agendada, backup |
| só com um cliente | dados daquele cliente |

## Armadilhas

- **Correlação não é causa.** Dois gráficos que sobem juntos podem ter uma terceira origem comum.
- **Raro não é impossível**, mas comece pelo comum. O certificado vencido é mais provável que um defeito no kernel.
- **Consertar o sintoma e parar.** Reiniciar resolveu? Ótimo para hoje. Sem entender o motivo, marque a data do próximo.

## Peça ajuda cedo

Combine um limite: 15 minutos sem avançar e você chama alguém. Explicar o problema em voz alta, por si só, resolve uma parte deles.
