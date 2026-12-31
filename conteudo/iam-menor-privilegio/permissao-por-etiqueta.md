A empresa tem 12 equipes e 4 ambientes. Com uma política para cada combinação, são 48 textos quase iguais, e cada equipe nova traz mais quatro. Existe outro caminho.

## Dois modelos

**Por função** (RBAC): "quem é do financeiro acessa isto". A lista de recursos está na política.

**Por atributo** (ABAC): "quem tem a etiqueta `equipe=X` acessa o que tem a etiqueta `equipe=X`". A política não cita equipe nenhuma:

```json
{
  "Effect": "Allow",
  "Action": ["ec2:StartInstances", "ec2:StopInstances"],
  "Resource": "*",
  "Condition": {
    "StringEquals": {"aws:ResourceTag/equipe": "${aws:PrincipalTag/equipe}"}
  }
}
```

Entrou a equipe treze? Basta criar os recursos e as pessoas com a etiqueta certa.

## A etiqueta virou permissão

Se quem tem a etiqueta manda, quem **muda** a etiqueta também manda. Uma pessoa que consegue etiquetar qualquer recurso se dá acesso a ele. Proteja em três pontos:

**Ao criar**, exija a etiqueta da própria equipe:

```json
"Condition": {"StringEquals": {"aws:RequestTag/equipe": "${aws:PrincipalTag/equipe}"}}
```

**Ao alterar**, só permita em recursos que já são dela, e sem trocar a chave `equipe`.

**Nas pessoas**, a etiqueta vem do cadastro da empresa, pela federação, e ninguém a edita na nuvem.

| Chave | Refere-se a |
|---|---|
| `aws:PrincipalTag/x` | quem pede |
| `aws:ResourceTag/x` | o recurso que já existe |
| `aws:RequestTag/x` | a etiqueta enviada no pedido |
| `aws:TagKeys` | os nomes das etiquetas enviadas |

## Limites do modelo

- Nem todo serviço aceita etiquetas como condição, e no S3 o comportamento é próprio. Confira na documentação.
- Um recurso **sem** etiqueta fica inacessível. Isso é seguro, mas gera dúvidas. Exija etiquetas na criação.
- "Quem tem acesso a isto?" fica mais difícil de responder: é preciso cruzar etiquetas. Prepare um relatório.
- Erros de grafia viram problemas de acesso: `Vendas` é diferente de `vendas`.

## Qual escolher

Use função quando há poucos perfis bem definidos, como "auditoria lê tudo". Use atributo quando a mesma regra se repete para muitos grupos. A maioria das empresas combina os dois: papéis por função, com um limite por etiqueta dentro deles.

## Comece pelas etiquetas

Antes de escrever políticas, combine o vocabulário: quais chaves são obrigatórias, quais valores são aceitos e quem os define. Três costumam bastar: `equipe`, `ambiente` e `dado`, com a classificação da informação. Além da segurança, elas respondem à pergunta que mais aparece no fim do mês: de quem é esta conta?
