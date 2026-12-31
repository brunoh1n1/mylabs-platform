A política de confiança é a fechadura do papel. Uma permissão perfeita atrás de uma fechadura aberta não protege nada.

## A estrutura

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": {"Service": "ec2.amazonaws.com"},
    "Action": "sts:AssumeRole"
  }]
}
```

Não há `Resource`, porque o recurso é o próprio papel.

## Os tipos de principal

| Principal | Quem é |
|---|---|
| `{"Service": "lambda.amazonaws.com"}` | um serviço da AWS |
| `{"AWS": "arn:...:role/plantao"}` | uma identidade específica |
| `{"AWS": "arn:...:root"}` | **qualquer** identidade daquela conta que tenha permissão para assumir |
| `{"Federated": "arn:...:oidc-provider/..."}` | um provedor externo de identidade |
| `"*"` | qualquer um, no mundo |

O terceiro engana. O nome `root` ali não é o usuário raiz: é "a conta delega a decisão às próprias políticas dela". Prefira apontar o papel exato.

## Os dois lados

Quando o principal é uma conta, quem assume também precisa de permissão:

```json
{"Effect": "Allow", "Action": "sts:AssumeRole",
 "Resource": "arn:aws:iam::111122223333:role/plantao-leitura"}
```

Nunca use `"Resource": "*"` aqui. A pessoa poderia assumir **qualquer** papel que confiasse na conta, inclusive um de administração criado no ano que vem.

## Em uso

```bash
aws sts assume-role \
  --role-arn arn:aws:iam::111122223333:role/plantao-leitura \
  --role-session-name ana
```

A resposta traz três valores: chave, segredo e **token de sessão**. Sem o terceiro, os dois primeiros não funcionam. Na prática, um perfil no arquivo de configuração faz isso sozinho.

O nome da sessão aparece na auditoria. Exija que ele identifique a pessoa. Senão, o registro dirá só que "o papel fez".

## Duração

O padrão é 1 hora, e o máximo é configurável até 12. Mais curto é mais seguro. Ao encadear papéis, quando um assume o outro, o teto é de 1 hora.

## Papel em máquinas

Na EC2, as credenciais chegam por um endereço interno, `169.254.169.254`. Uma falha que faça a aplicação buscar endereços à escolha do atacante permitiria roubá-las. Exija a versão 2 do serviço de metadados, que pede antes um token por um método que essas falhas raramente conseguem usar:

```bash
aws ec2 modify-instance-metadata-options --instance-id i-0abc \
  --http-tokens required --http-put-response-hop-limit 1
```

## Revogar

Credenciais temporárias não podem ser apagadas uma a uma. Para cortar sessões roubadas, use no papel a opção de revogar sessões ativas: ela acrescenta uma negação para tudo o que foi emitido **antes** daquele momento.
