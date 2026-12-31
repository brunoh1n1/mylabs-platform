Quem entende bem um modelo de acesso aprende o segundo em um dia. O que confunde são as palavras iguais com sentidos diferentes.

## Dicionário

| Ideia | AWS | Azure | Google Cloud |
|---|---|---|---|
| fronteira forte | conta | assinatura | projeto |
| agrupamento | unidade organizacional | grupo de gerenciamento | pasta |
| identidade de programa | papel | identidade gerenciada | conta de serviço |
| conjunto de permissões | política | definição de função | papel (*role*) |
| entrega | anexar a política | atribuição de função | vínculo (*binding*) |
| teto da organização | SCP | Azure Policy, em parte | política de negação e da organização |
| auditoria | CloudTrail | Activity Log | Cloud Audit Logs |

Cuidado com a palavra **papel**: na AWS, é uma identidade que se assume. No Google Cloud, é uma lista de permissões.

## Azure

Uma atribuição une três coisas: **quem**, **qual função** e **em qual escopo**:

```bash
az role assignment create \
  --assignee ID-DA-IDENTIDADE \
  --role "Storage Blob Data Reader" \
  --scope /subscriptions/SUB/resourceGroups/loja/providers/Microsoft.Storage/storageAccounts/vendas
```

Dois pontos que derrubam iniciantes:

- Existem **dois** sistemas: as funções do Entra ID, para o diretório de pessoas, e as do Azure, para recursos. Ser administrador de um não dá o outro automaticamente.
- Existem ações de **controle** e de **dados**. Quem é `Contributor` administra a conta de armazenamento, mas não lê os arquivos com a própria identidade. Porém, pode ler a **chave** da conta e, com ela, tudo. Desative o acesso por chave.

## Google Cloud

```bash
gcloud projects add-iam-policy-binding loja-prod \
  --member "serviceAccount:relatorios@loja-prod.iam.gserviceaccount.com" \
  --role roles/storage.objectViewer
```

- Evite os papéis básicos `Owner`, `Editor` e `Viewer`: são enormes e anteriores ao modelo atual.
- Evite baixar chaves de contas de serviço. São arquivos permanentes, o mesmo problema das chaves da AWS. Use a federação ou a identidade ligada ao recurso.
- `roles/iam.serviceAccountTokenCreator` e `roles/iam.serviceAccountUser` são os equivalentes do `PassRole`: permitem agir como outra identidade.

## Herança

Nos dois, a permissão **desce** na hierarquia e não pode ser retirada embaixo com uma concessão. Um acesso dado na pasta vale para todos os projetos dela, para sempre. Conceda no nível **mais baixo** que resolve.

A AWS não tem essa herança: as políticas de uma conta não passam para outra, e a organização só impõe tetos.

## O que nunca muda

1. Identidade temporária no lugar de chave.
2. Grupos no lugar de pessoas.
3. O menor escopo possível.
4. Atenção às permissões que mudam permissões.
5. Registro em um lugar que o administrador não alcança.

Leve esta lista para qualquer provedor, inclusive um que ainda não existe.
