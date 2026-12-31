Uma auditoria que procura só `"Action": "*"` encontra os administradores declarados. Os perigosos são os outros.

## Mudar permissões

| Permissão | Caminho |
|---|---|
| `iam:CreatePolicyVersion` | cria uma versão da própria política, com `*`, e a torna padrão |
| `iam:AttachUserPolicy`, `iam:AttachRolePolicy` | anexa a política de administrador a si mesmo |
| `iam:PutUserPolicy`, `iam:PutRolePolicy` | escreve uma política nova em si mesmo |
| `iam:AddUserToGroup` | entra no grupo dos administradores |
| `iam:UpdateAssumeRolePolicy` | altera a confiança de um papel forte e o assume |

## Tornar-se outra pessoa

| Permissão | Caminho |
|---|---|
| `iam:CreateAccessKey` | cria uma chave para um administrador |
| `iam:CreateLoginProfile`, `iam:UpdateLoginProfile` | define a senha de outra pessoa |
| `sts:AssumeRole` em `*` | assume qualquer papel que confie na conta |

## Agir por um serviço

O `iam:PassRole` permite **entregar** um papel a um serviço. Combinado com algo que executa código, dá os poderes daquele papel:

- com `ec2:RunInstances`: uma máquina com o papel;
- com `lambda:CreateFunction` e `lambda:InvokeFunction`: uma função;
- com `ecs:RunTask`, `glue:CreateJob`, `cloudformation:CreateStack` e muitos outros.

E há a versão sem `PassRole`: `lambda:UpdateFunctionCode` troca o código de uma função que **já tem** um papel forte. `ssm:SendCommand` executa comandos em máquinas que já têm os delas.

## Ler também escala

- `secretsmanager:GetSecretValue` em `*`: todas as senhas.
- `s3:GetObject` no balde do estado do Terraform: senhas em texto puro.
- `ec2:DescribeInstanceAttribute`: os dados de inicialização das máquinas, onde muita gente esquece segredos.

## Cortar o caminho

1. **`PassRole` sempre com o papel exato** e com `iam:PassedToService`.
2. **Limite de permissões** obrigatório para tudo o que a equipe criar.
3. **Separação:** quem publica código não é quem administra identidades.
4. **Uma regra da organização** que protege os papéis críticos:

```json
{"Effect": "Deny", "Action": "iam:*",
 "Resource": "arn:aws:iam::*:role/seguranca-*",
 "Condition": {"ArnNotLike": {"aws:PrincipalArn": "arn:aws:iam::*:role/seguranca-admin"}}}
```

5. **Alerta** para qualquer uso das ações deste texto. São raras no dia a dia, então geram poucos avisos falsos.

## Ferramentas

`Cloudsplaining` lê as políticas e aponta excessos. `PMapper` e `Pacu` montam o mapa de caminhos. Use-as em contas suas, com autorização. O que elas encontram em minutos, um atacante também encontra.
