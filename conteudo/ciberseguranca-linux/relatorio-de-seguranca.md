O melhor trabalho técnico perde o valor se ninguém entende o relatório. Este é o formato que funciona.

## A primeira página

Escreva para quem tem dois minutos e o poder de decidir:

> **Resumo.** Em 12/01, uma pessoa não autorizada acessou o servidor da loja por 40 minutos, usando uma senha fraca da conta de publicação. Criou formas de voltar, já removidas. Não encontramos sinal de cópia de dados de clientes, mas a ausência de registros de rede impede afirmar com certeza.
>
> **Risco atual:** baixo. A entrada foi fechada, e as credenciais, trocadas.
>
> **Decisão necessária:** aprovar o acesso só por chave em todos os servidores.

Repare no que ela **não** tem: siglas, nomes de ferramentas e adjetivos assustadores.

## O corpo

1. **Escopo:** o que foi analisado, e o que não foi.
2. **Linha do tempo**, em UTC, com a fonte de cada fato.
3. **Causa:** o que permitiu a entrada e o avanço.
4. **O que foi feito.**
5. **Indicadores:** endereços, contas, arquivos e somas, para procurar em outros sistemas.
6. **Recomendações**, em ordem de prioridade.

## Recomendações que são seguidas

| Fraca | Forte |
|---|---|
| "Melhorar a política de senhas" | "Desligar a entrada por senha no SSH, em 3 servidores, até 20/01. Dono: infraestrutura" |
| "Monitorar melhor" | "Alertar quando houver 10 falhas seguidas de sucesso. A regra está no anexo B" |

Cinco recomendações com dono e prazo valem mais que quarenta genéricas.

## O tom

- Descreva a condição, não a pessoa: "a conta tinha uma senha presente em listas públicas", e não "o Fulano usou uma senha ridícula".
- Diga o que funcionou bem. Quem percebeu o comportamento estranho e avisou merece aparecer.
- Não exagere. "Crítico" em tudo significa crítico em nada.

## O que não vai no relatório

Senhas, chaves e dados pessoais encontrados. Se precisar citar, use só uma parte: `AKIA...7Q2P`. O relatório circula por e-mail e é encaminhado. E o próprio documento, com a descrição das falhas, é valioso para um atacante: restrinja a distribuição.

## Teste autorizado

Quando o trabalho é um teste de invasão, tudo começa com um documento **assinado antes**:

- quais sistemas entram e quais não;
- datas e horários;
- técnicas permitidas e proibidas;
- quem avisar em uma emergência;
- o que fazer com os dados encontrados.

Sem isso, é crime, mesmo que a pessoa que pediu seja o dono da empresa e tenha feito o pedido por mensagem.

## Seu próximo passo

Continue praticando em ambientes feitos para isso, como CTFs e máquinas de laboratório. Acompanhe os avisos do CERT.br. E escolha um lado para se aprofundar: defesa e detecção, resposta a incidentes, segurança de aplicações, nuvem ou testes autorizados. Todos precisam da base que você construiu aqui.
