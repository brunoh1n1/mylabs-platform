Eliminar a chave guardada é metade do trabalho. A outra metade é dar à pipeline só o que cada etapa precisa.

## Dois papéis, no mínimo

| Papel | Quem assume | Pode |
|---|---|---|
| `loja-verificar` | pull requests | só ler, para mostrar o plano |
| `loja-publicar` | a `main`, ou o environment `producao` | publicar **aquele** sistema |

O código de um pull request ainda não foi revisado. Se ele roda com permissão de publicar, qualquer pessoa que abra um pedido publica o que quiser.

## No GitHub Actions

```yaml
permissions:
  contents: read

jobs:
  publicar:
    if: github.ref == 'refs/heads/main'
    environment: producao
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@v7
      - uses: aws-actions/configure-aws-credentials@SHA-DO-COMMIT
        with:
          role-to-assume: arn:aws:iam::111122223333:role/loja-publicar
          aws-region: sa-east-1
      - run: ./publicar.sh
```

O `id-token: write` não dá permissão de escrita em nada: ele autoriza o job a **pedir** o documento de identidade. Declare-o só no job que precisa.

## O papel de publicação

Para um serviço em contêineres, ele precisa de pouco:

- enviar a imagem para **um** repositório;
- registrar uma nova definição de tarefa;
- atualizar **um** serviço;
- repassar (`iam:PassRole`) **os papéis da tarefa**, e nenhum outro.

A última merece atenção. `iam:PassRole` com `"*"` permite entregar qualquer papel à tarefa, inclusive um de administração. A pipeline passaria a poder tudo, por um caminho indireto. O próximo módulo trata disso.

```json
{"Effect": "Allow", "Action": "iam:PassRole",
 "Resource": "arn:aws:iam::111122223333:role/loja-tarefa",
 "Condition": {"StringEquals": {"iam:PassedToService": "ecs-tasks.amazonaws.com"}}}
```

## Migrar sem parar

1. Crie o provedor OIDC e o papel, ao lado da chave atual.
2. Troque **um** fluxo e confirme no registro de auditoria que ele usa o papel.
3. Troque os outros.
4. **Desative** a chave, sem apagar, e espere uma ou duas semanas.
5. Se ninguém reclamou, apague.

O passo 4 permite voltar em segundos se algo esquecido ainda a usava.

## Funciona em toda parte

O mesmo padrão vale para GitLab, para clusters Kubernetes e para o Azure e o Google Cloud, onde se chama federação de identidade de carga de trabalho. Aprendido uma vez, é aproveitado em todos: um emissor assina, o destino confere e a regra diz **quem**.

## Impedir a volta

Depois da migração, evite que a chave renasça: uma política da organização que nega `iam:CreateAccessKey`, com exceção para um único papel de emergência. E uma varredura de segredos no repositório, para barrar o que escapar.
