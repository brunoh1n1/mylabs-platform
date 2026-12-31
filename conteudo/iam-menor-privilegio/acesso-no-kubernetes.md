O Kubernetes tem o próprio sistema de permissões, o RBAC. É menor que o da AWS e tem as suas armadilhas.

## As quatro peças

| Objeto | O que é | Alcance |
|---|---|---|
| `Role` | lista de permissões | um namespace |
| `ClusterRole` | lista de permissões | o cluster, ou reutilizável |
| `RoleBinding` | entrega um papel a alguém | um namespace |
| `ClusterRoleBinding` | entrega a alguém | **o cluster inteiro** |

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata: {name: leitor, namespace: loja}
rules:
  - apiGroups: [""]
    resources: [pods, pods/log]
    verbs: [get, list, watch]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata: {name: leitor-suporte, namespace: loja}
subjects:
  - {kind: Group, name: suporte, apiGroup: rbac.authorization.k8s.io}
roleRef: {kind: Role, name: leitor, apiGroup: rbac.authorization.k8s.io}
```

## Detalhes que pegam

- **`apiGroups`**: `""` é o grupo central, de pods, serviços e segredos. Deployments estão em `apps`. Errar o grupo dá acesso negado sem explicação.
- **Sub-recursos** são separados: `pods/log`, `pods/exec`, `deployments/scale`. Ter `get` em `pods` não dá os registros.
- **`resourceNames`** limita a objetos específicos, mas não funciona com `create`, porque o nome ainda não é conhecido na autorização.
- Um `RoleBinding` pode apontar para um `ClusterRole`: usa a lista dele, só naquele namespace. É a forma certa de reaproveitar.
- **Não há negação.** Para tirar, é preciso não dar.

## O que vale mais do que parece

| Permissão | Consequência |
|---|---|
| `list` ou `watch` em `secrets` | lê o **conteúdo** de todos |
| `create` em `pods` | monta qualquer segredo do namespace e usa qualquer conta de serviço dele |
| `create` em `pods/exec` | entra em um contêiner e age como ele |
| `escalate`, `bind`, `impersonate` | vira quem quiser |
| `*` em `*` | administrador |

## Contas de serviço

Todo pod roda com uma. Se você não diz qual, usa a `default`. E, por padrão, um token é montado dentro do contêiner, mesmo que ele nunca fale com a API do Kubernetes. Desligue quando não precisa:

```yaml
spec:
  serviceAccountName: loja-web
  automountServiceAccountToken: false
```

Crie uma conta por aplicação. Se todas usam a `default`, a permissão dada a uma vale para todas.

## Perguntar ao cluster

```bash
kubectl auth can-i list secrets -n loja \
  --as system:serviceaccount:loja:loja-web
kubectl auth can-i --list -n loja --as system:serviceaccount:loja:loja-web
```

O segundo mostra tudo o que aquela identidade pode. Rode para cada conta de serviço: leva cinco minutos e costuma revelar uma instalação de terceiros com poder de administrador.

## E na nuvem

Um pod que precisa do S3 não deve receber uma chave. Os serviços gerenciados ligam a conta de serviço do Kubernetes a um papel da nuvem, com o mesmo OIDC do módulo 6. O emissor, desta vez, é o próprio cluster.
