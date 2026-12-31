Uma credencial roubada costuma ser usada de outro lugar, em outra região, sem a segunda etapa. Condições transformam esses sinais em barreiras.

## Como são avaliadas

```json
"Condition": {
  "StringEquals": {"aws:RequestedRegion": ["sa-east-1", "us-east-1"]},
  "Bool": {"aws:SecureTransport": "true"}
}
```

- entre **operadores** e entre **chaves**: E;
- entre **valores** da mesma chave: OU.

## A chave ausente

| Operador | Chave ausente no pedido |
|---|---|
| `StringEquals`, `Bool`, `IpAddress` | falso |
| `StringNotEquals`, `NotIpAddress` | **verdadeiro** |
| qualquer um com `IfExists` | verdadeiro |

Um exemplo real do problema. Você quer negar tudo sem a segunda etapa:

```json
{"Effect": "Deny", "Action": "*", "Resource": "*",
 "Condition": {"Bool": {"aws:MultiFactorAuthPresent": "false"}}}
```

Um pedido feito com chave de acesso permanente **não traz** essa informação. A condição dá falso, a negação não se aplica, e o pedido passa. O correto é `BoolIfExists`: se a informação falta, considera verdadeiro, e nega.

Regra prática: em um `Deny`, pense **primeiro** no que acontece quando a chave não vem.

## Receitas

**Só da rede da empresa:**

```json
{"Effect": "Deny", "Action": "*", "Resource": "*",
 "Condition": {
   "NotIpAddress": {"aws:SourceIp": "203.0.113.0/24"},
   "Bool": {"aws:ViaAWSService": "false"}}}
```

A segunda linha evita bloquear serviços da AWS que agem em nome da pessoa, a partir dos endereços deles.

**Só nas regiões usadas:**

```json
{"Effect": "Deny",
 "NotAction": ["iam:*", "sts:*", "organizations:*", "route53:*", "cloudfront:*", "support:*"],
 "Resource": "*",
 "Condition": {"StringNotEquals": {"aws:RequestedRegion": "sa-east-1"}}}
```

O `NotAction` com `Deny` diz "negue tudo, menos estes". São serviços globais, que respondem por `us-east-1`. Sem a exceção, você perde o acesso ao próprio IAM.

Cuidado: `NotAction` com **`Allow`** permite tudo o que **não** está na lista, inclusive serviços que ainda nem existem. Quase nunca é o que se quer.

**Pasta de cada pessoa**, com variável:

```json
"Resource": "arn:aws:s3:::casa/${aws:username}/*"
```

**Conexão cifrada**, na política do balde: negar quando `aws:SecureTransport` for `false`.

## Teste os dois lados

Para cada condição, confira pelo menos três pedidos: um que deve passar, um que deve ser negado e um **sem a chave**. O terceiro é o que quase ninguém testa.
