Dar permissão é fácil de entender. Os tetos confundem porque não dão nada: eles dizem até onde as permissões **podem** chegar.

## O limite de permissões

O *permissions boundary* é preso a um usuário ou papel. A permissão real é a **interseção**:

```text
política: s3:*, ec2:*, iam:*
limite:   s3:*, dynamodb:*
real:     s3:*
```

O `dynamodb` está no limite e não na política, então não vale. O `ec2` está na política e não no limite, então também não.

### Para que serve

Para **delegar** com segurança. Você quer que a equipe crie papéis para os próprios sistemas, sem esperar por ninguém. O risco é ela criar um papel com acesso total e usá-lo. Com o limite, você permite criar papéis **somente se** o novo papel tiver o limite da equipe:

```json
{
  "Effect": "Allow",
  "Action": ["iam:CreateRole", "iam:PutRolePolicy"],
  "Resource": "arn:aws:iam::111122223333:role/equipe-*",
  "Condition": {"StringEquals": {
    "iam:PermissionsBoundary": "arn:aws:iam::111122223333:policy/limite-equipe"}}
}
```

E negue `iam:DeleteRolePermissionsBoundary`, senão basta remover o teto depois.

## A política da organização

A SCP vale para **contas inteiras**, incluindo o usuário raiz de cada conta membro. Não vale para a conta de gerenciamento, e por isso essa conta deve ficar vazia, sem sistemas.

Bons usos:

- impedir que o registro de auditoria seja desligado;
- bloquear regiões que a empresa não usa;
- impedir a saída da organização;
- proibir a criação de chaves de acesso permanentes;
- impedir que a proteção contra acesso público do S3 seja desativada.

Há também a **RCP**, que faz o mesmo do lado do recurso: por exemplo, "nenhum balde desta organização aceita pedidos de fora dela".

## A política de sessão

Ao assumir um papel, dá para passar uma política a mais, que reduz as permissões **só daquela sessão**. Útil quando um programa atende vários clientes: ele assume o mesmo papel, limitado ao cliente da vez.

## Testar antes de ligar

Uma SCP errada para a empresa inteira em segundos. O caminho seguro:

1. aplique em uma conta de teste;
2. confira nos registros quem teria sido bloqueado;
3. avance por grupos de contas;
4. mantenha uma identidade de emergência, fora da regra e vigiada.

## Prefira negar

Há dois estilos de SCP. O de **permissão** lista tudo o que pode, e cada serviço novo exige mudança. O de **negação** mantém a regra padrão que permite tudo e acrescenta bloqueios específicos. O segundo é bem mais fácil de manter e é o mais usado.
