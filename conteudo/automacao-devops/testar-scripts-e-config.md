Automação também é código, e quase ninguém a testa. Não é preciso muito: poucas conferências pegam a maior parte dos erros antes da produção.

## Análise estática: os erros sem executar

É o teste mais barato que existe. Uma ferramenta lê o arquivo e aponta problemas:

| Arquivo | Ferramenta |
|---|---|
| Bash | `shellcheck`, `bash -n` |
| Python | `ruff` |
| Dockerfile | `hadolint` |
| GitHub Actions | `actionlint` |
| Terraform | `terraform validate`, `tflint` |
| Kubernetes | `kubeconform` |
| YAML em geral | `yamllint` |

Rode todas no primeiro job da pipeline. Levam segundos e barram muita coisa.

## Testar um script de verdade

Um script lê e grava arquivos. Dê a ele uma pasta temporária e confira o que sobrou:

```bash
#!/usr/bin/env bash
set -euo pipefail
pasta=$(mktemp -d)
trap 'rm -rf "$pasta"' EXIT

touch -d '10 days ago' "$pasta/velho.log"
touch "$pasta/novo.log"

./limpar.sh "$pasta"

[ ! -e "$pasta/velho.log" ] || { echo "FALHOU: não apagou o velho"; exit 1; }
[ -e "$pasta/novo.log" ]    || { echo "FALHOU: apagou o novo"; exit 1; }
echo "ok"
```

Repare que há dois testes. Conferir só que apagou o velho deixaria passar um script que apaga **tudo**. Sempre teste também o que **não** deve acontecer.

Para muitos testes, o `bats` organiza e formata os resultados.

## Trocar um comando por um falso

O script chama o `aws` ou o `kubectl`? Crie uma versão falsa e coloque-a na frente no `PATH`:

```bash
mkdir falsos
printf '#!/bin/bash\necho "$@" >> chamadas.txt\n' > falsos/kubectl
chmod +x falsos/kubectl
PATH="$PWD/falsos:$PATH" ./publicar.sh
grep -q 'rollout status' chamadas.txt
```

Você confere **o que seria feito**, sem tocar em nada.

## Conferir configuração

Valide o conteúdo, e não só o formato. Um YAML perfeito pode ter uma porta absurda:

```python
import yaml

c = yaml.safe_load(open("config.yaml"))
assert 1024 <= c["porta"] <= 65535, "porta fora do intervalo"
assert c["replicas"] >= 2, "produção exige ao menos 2 réplicas"
```

Essa ideia tem nome, *policy as code*: as regras da empresa viram testes que rodam em todo pull request. Ferramentas como OPA e Conftest fazem isso em grande escala.

## Teste de fumaça

Depois de publicar, confira o básico no sistema real: a página abre? O login responde? A versão é a nova? São três ou quatro pedidos, em menos de um minuto. Se falhar, volte atrás automaticamente. Você vai montar exatamente isso no módulo 9.

## Quanto testar

Pense no custo do erro. Um script que gera um relatório interno pede um teste simples. Um que apaga arquivos em produção pede testes para cada situação em que ele **não** deve apagar.
