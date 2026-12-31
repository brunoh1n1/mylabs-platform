Escrever a política mínima de primeira é difícil, porque ninguém sabe de cabeça tudo o que um programa usa. O caminho realista é estreitar em etapas.

## O ciclo

1. **Comece por um modelo.** As políticas prontas da AWS por função servem de ponto de partida, e não de chegada.
2. **Rode em um ambiente de teste** e exercite todas as funções, inclusive as raras.
3. **Veja o que foi usado** nos registros do CloudTrail.
4. **Escreva** a política só com aquilo.
5. **Teste de novo** e acrescente o que faltar, a partir das mensagens de erro.
6. **Repita** a cada poucos meses.

O IAM Access Analyzer faz os passos 3 e 4: lê os registros de até 90 dias e propõe uma política. Ele não conhece as tarefas anuais, então revise.

## Ações: os níveis

Cada ação pertence a um nível de acesso:

| Nível | Exemplo | Risco |
|---|---|---|
| listar | `s3:ListBucket` | ver que existe |
| ler | `s3:GetObject` | vazar |
| gravar | `s3:PutObject` | alterar, apagar |
| etiquetar | `ec2:CreateTags` | burlar regras por etiqueta |
| **permissões** | `s3:PutBucketPolicy` | dar acesso a outros |

O último é o que mais se esquece. `s3:*` parece ser "tudo de arquivos" e inclui `s3:PutBucketPolicy`, que torna o balde público.

O curinga parcial tem utilidade: `ec2:Describe*` só lê. Já `s3:Put*` inclui `PutBucketPolicy`. Olhe a lista antes de usar.

## Recursos: o detalhe do serviço

Nem toda ação aceita um recurso específico. `ec2:DescribeInstances` exige `"*"`. A documentação de cada serviço, na *Service Authorization Reference*, traz a tabela. Se você limitar uma ação que não aceita limite, ela simplesmente **não funciona**, e o erro não explica.

Nesse caso, separe em duas regras: uma com `"*"` só para o que exige e outra com o recurso exato para o resto.

## Escreva para ser lido

```json
{
  "Sid": "GravarRelatoriosDoMes",
  "Effect": "Allow",
  "Action": "s3:PutObject",
  "Resource": "arn:aws:s3:::relatorios/mensal/*"
}
```

- Use o `Sid` para dizer a **intenção**.
- Uma regra por intenção, e não uma por serviço.
- Guarde no Git, com revisão. O histórico conta por que cada permissão existe.
- Valide na pipeline: `aws accessanalyzer validate-policy` aponta erros e excessos.

## Sem travar o time

Se pedir acesso leva duas semanas, as pessoas pedem tudo de uma vez, ou compartilham credenciais. Menor privilégio só funciona com um caminho **rápido** para conseguir mais: um pedido simples, aprovação em minutos e prazo para expirar.

Meça o tempo entre o pedido e o acesso. Esse número prevê melhor a segurança real que a quantidade de políticas escritas.
