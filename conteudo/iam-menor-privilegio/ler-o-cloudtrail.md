Todo pedido à nuvem deixa um registro. Saber lê-lo responde a duas perguntas muito diferentes: "o que o invasor fez?" e "do que este sistema precisa?".

## Anatomia de um evento

```json
{
  "eventTime": "2026-01-15T09:12:44Z",
  "eventSource": "s3.amazonaws.com",
  "eventName": "GetObject",
  "awsRegion": "sa-east-1",
  "sourceIPAddress": "203.0.113.7",
  "userIdentity": {
    "type": "AssumedRole",
    "arn": "arn:aws:sts::111122223333:assumed-role/relatorios/ana"
  },
  "requestParameters": {"bucketName": "vendas", "key": "jan.csv"},
  "errorCode": "AccessDenied"
}
```

- O `errorCode` só aparece se houve erro.
- No ARN de um papel assumido, o final é o **nome da sessão**. Por isso ele precisa identificar a pessoa.
- `sourceIPAddress` pode trazer o nome de um serviço da AWS, quando ele agiu por alguém.

## O que é registrado

| Tipo | Exemplo | Ligado por padrão? |
|---|---|---|
| gerenciamento | criar papel, alterar política | sim, no histórico de 90 dias |
| dados | ler um objeto do S3 | **não**, tem custo |

A segunda linha surpreende muita gente no pior momento. Se um balde sensível foi acessado e os eventos de dados estavam desligados, não há como saber **quais** arquivos foram lidos. Ligue-os ao menos nos baldes com dados pessoais.

E o histórico padrão só cobre 90 dias. Crie uma trilha que grave em um balde de outra conta, com validação de integridade.

## Perguntas úteis com jq

```bash
# ações de um papel, com a quantidade
jq -r 'select(.userIdentity.arn | test("role/relatorios/"))
       | .eventSource + " " + .eventName' trilha.jsonl | sort | uniq -c | sort -rn

# tudo o que foi negado, por identidade
jq -r 'select(.errorCode == "AccessDenied") | .userIdentity.arn' trilha.jsonl | sort | uniq -c
```

Muitas negações da mesma identidade, em ações variadas e poucos minutos, têm cara de alguém testando o que consegue fazer.

## Do evento para a permissão

Em geral, `s3.amazonaws.com` com `GetObject` corresponde a `s3:GetObject`. Existem exceções que pregam peças:

| Evento | Permissão |
|---|---|
| `ListObjectsV2` | `s3:ListBucket` |
| `ListBuckets` | `s3:ListAllMyBuckets` |
| `HeadObject` | `s3:GetObject` |
| `Invoke`, na Lambda | `lambda:InvokeFunction` |

O Access Analyzer conhece essas traduções e gera a política por você. Entender o processo ajuda a revisar o que ele propõe.

## Na investigação

Comece pela identidade comprometida e liste tudo o que ela fez, em ordem. Depois procure o que ela **criou**: usuários, chaves, papéis, funções. Cada um é uma nova identidade a investigar. A busca só termina quando não aparece nada novo.
