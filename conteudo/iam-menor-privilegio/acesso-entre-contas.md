Fornecedores pedem acesso à sua conta para monitorar, fazer backup ou calcular custos. Fazer isso bem leva dez minutos. Fazer mal já causou vazamentos famosos.

## O jeito errado

"Crie um usuário e nos envie a chave de acesso." A chave é permanente, fica guardada no sistema de outra empresa e continua valendo depois do fim do contrato. Se um fornecedor só aceita isso, é um sinal sobre o cuidado dele.

## O jeito certo

Um papel na **sua** conta, que confia na conta do fornecedor, com um **identificador externo**:

```json
{
  "Effect": "Allow",
  "Principal": {"AWS": "arn:aws:iam::444455556666:role/coletor"},
  "Action": "sts:AssumeRole",
  "Condition": {"StringEquals": {"sts:ExternalId": "mar-azul-7f3c91"}}
}
```

## Por que o identificador

O fornecedor atende mil clientes com o **mesmo** papel `coletor`. Cada cliente informa, no painel dele, o ARN do papel a ser usado.

Sem o identificador, um cliente mal-intencionado informa o **seu** ARN. O fornecedor assume o papel, porque a sua confiança o aceita, e mostra os seus dados na tela do atacante. O fornecedor é o "ajudante confuso" (*confused deputy*): tem o poder e foi enganado sobre em nome de quem usá-lo.

Com o identificador, gerado **pelo fornecedor** e único por cliente, o pedido do atacante leva o código dele, e não o seu.

Ele não é uma senha: pode aparecer na configuração. O que o protege é o fornecedor nunca deixar que um cliente **escolha** o código.

## O mesmo problema com serviços

Você permite que o serviço de notificações grave na sua fila:

```json
{"Effect": "Allow", "Principal": {"Service": "sns.amazonaws.com"},
 "Action": "sqs:SendMessage", "Resource": "arn:aws:sqs:sa-east-1:111122223333:pedidos"}
```

O serviço atende todas as contas do mundo. Diga em nome de quem ele pode agir:

```json
"Condition": {
  "StringEquals": {"aws:SourceAccount": "111122223333"},
  "ArnLike": {"aws:SourceArn": "arn:aws:sns:sa-east-1:111122223333:pedidos"}
}
```

## Baldes compartilhados

Na política do balde, evite `"Principal": "*"`. Se precisa abrir para a empresa toda, limite pela organização:

```json
{"Effect": "Allow", "Principal": "*", "Action": "s3:GetObject",
 "Resource": "arn:aws:s3:::modelos/*",
 "Condition": {"StringEquals": {"aws:PrincipalOrgID": "o-exemplo123"}}}
```

E mantenha ligado o *Block Public Access* na conta inteira. Ele impede que um balde fique público por engano, mesmo que a política diga o contrário.

## Descobrir o que já está aberto

O IAM Access Analyzer lista todos os recursos acessíveis de fora da sua conta ou organização. Ligue-o hoje: é gratuito para isso. A primeira lista costuma trazer pelo menos uma surpresa.

E, para cada acesso externo, registre: quem é, para quê, quem aprovou e **quando revisar**.
