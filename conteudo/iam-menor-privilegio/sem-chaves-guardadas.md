OIDC, ou OpenID Connect, é um padrão para um sistema provar a outro quem alguém é. Ele permite que uma pipeline acesse a nuvem sem guardar nenhum segredo.

## A conversa

1. A pipeline pede ao GitHub um token de identidade.
2. O GitHub devolve um JWT assinado, com os dados da execução.
3. A pipeline envia o JWT à nuvem e pede um papel.
4. A nuvem confere a assinatura com as chaves públicas do GitHub, a validade, o destinatário e a **sua** regra de confiança.
5. Se tudo confere, devolve credenciais temporárias.

Nada foi guardado, e nada precisa ser trocado.

## Dentro do JWT

São três partes, separadas por pontos, em Base64 para endereços: cabeçalho, conteúdo e assinatura. O conteúdo pode ser lido por qualquer um:

```bash
cut -d. -f2 token.txt | tr '_-' '/+' | base64 -d 2>/dev/null | jq .
```

| Campo | Significa |
|---|---|
| `iss` | quem emitiu |
| `aud` | para quem é |
| `sub` | quem está pedindo |
| `exp` | quando expira |

Ler não é conferir. Quem recebe um JWT precisa validar a assinatura, sempre com uma biblioteca.

## O `sub` do GitHub

O formato muda conforme o evento:

| Situação | `sub` |
|---|---|
| envio para a main | `repo:mar-azul/loja:ref:refs/heads/main` |
| etiqueta | `repo:mar-azul/loja:ref:refs/tags/v1.2.0` |
| pull request | `repo:mar-azul/loja:pull_request` |
| com *environment* | `repo:mar-azul/loja:environment:producao` |

Atenção à última: se o job usa um *environment*, o `sub` **deixa** de trazer a branch. A regra que esperava `ref:refs/heads/main` para de funcionar, e é comum alguém "resolver" com um asterisco. O certo é confiar no *environment* e, nele, configurar quais branches podem usá-lo.

## O formato com identificadores

Nomes podem ser reaproveitados. Se uma organização é apagada, outra pessoa pode registrar o mesmo nome e receber um `sub` idêntico. Por isso, repositórios criados, renomeados ou transferidos depois de **15 de julho de 2026** usam um formato com números que nunca se repetem:

```text
repo:mar-azul@123456/loja@456789:ref:refs/heads/main
```

Os mais antigos seguem no formato da tabela, a menos que você ative o novo nas configurações. A sua regra precisa usar o **mesmo** formato do repositório. Na dúvida, veja o `sub` de uma execução real antes de escrevê-la.

## A confiança

```json
{
  "Effect": "Allow",
  "Principal": {"Federated": "arn:aws:iam::111122223333:oidc-provider/token.actions.githubusercontent.com"},
  "Action": "sts:AssumeRoleWithWebIdentity",
  "Condition": {"StringEquals": {
    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
    "token.actions.githubusercontent.com:sub": "repo:mar-azul/loja:ref:refs/heads/main"
  }}
}
```

## Curingas perigosos

- `repo:mar-azul/*`: qualquer repositório da organização, inclusive o de testes de alguém.
- `repo:mar-azul/loja:*`: qualquer branch **e** qualquer pull request. Quem consegue abrir uma branch consegue publicar.
- `repo:mar-azul*`: também combina com `mar-azul-falsa/qualquer`, uma organização que qualquer um pode criar.

Use `StringEquals` sempre que puder. O `StringLike` só quando o curinga for realmente necessário, e nunca antes da barra do repositório.
