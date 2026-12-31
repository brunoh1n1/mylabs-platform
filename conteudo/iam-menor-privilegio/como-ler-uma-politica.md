Na nuvem, quase tudo é uma chamada de API, e o IAM decide quem pode fazer cada uma. Boa parte dos incidentes sérios não quebra nada: usa uma permissão que sobrava.

## As quatro partes

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["s3:GetObject"],
    "Resource": "arn:aws:s3:::relatorios/*"
  }]
}
```

- **Effect**: permite ou nega.
- **Action**: a operação.
- **Resource**: em que objeto.
- **Condition** (opcional): em que situação.

## Como a decisão é tomada

1. Tudo começa **negado**.
2. Um `Allow` que combine libera.
3. Um `Deny` explícito vence qualquer `Allow`.

## O detalhe que mais confunde no S3

O balde e os objetos são recursos diferentes:

| Ação | Recurso |
|---|---|
| `s3:ListBucket` | `arn:aws:s3:::relatorios` |
| `s3:GetObject` | `arn:aws:s3:::relatorios/*` |

Trocar um pelo outro gera um "acesso negado" difícil de entender, e muita gente "resolve" com `*`.

## Cuidado com o asterisco

`"Action": "s3:*"` inclui apagar o balde e torná-lo público. Se uma credencial vazar, o estrago é do tamanho da permissão. Comece pelo mínimo e acrescente quando faltar: o erro diz exatamente qual ação foi negada.

## Prefira identidade temporária

Chaves fixas vazam e ficam válidas por anos. Funções (*roles*) entregam credenciais que expiram sozinhas. Use-as para máquinas, pipelines e pessoas.
