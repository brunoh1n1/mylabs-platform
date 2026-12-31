Hooks são scripts que o Git executa sozinho em certos momentos. Servem para conferir o trabalho antes que o erro chegue aos outros.

## Onde ficam

Na pasta `.git/hooks`. Há exemplos ali com o final `.sample`. Para ativar um hook, crie um arquivo com o nome certo, sem extensão e com permissão de execução:

```bash
cat > .git/hooks/pre-commit <<'FIM'
#!/usr/bin/env bash
set -euo pipefail
python3 -m compileall -q src
FIM
chmod +x .git/hooks/pre-commit
```

Se o script terminar com erro, o Git cancela a operação.

## Os mais úteis

| Hook | Quando roda | Uso comum |
|---|---|---|
| `pre-commit` | antes de criar o commit | formatação, sintaxe, segredos |
| `commit-msg` | depois de escrever a mensagem | exigir um padrão |
| `pre-push` | antes de enviar | rodar os testes |

O `commit-msg` recebe como argumento o caminho do arquivo com a mensagem:

```bash
#!/usr/bin/env bash
grep -qE '^(feat|fix|docs|test|chore): .{10,}' "$1" || {
  echo "Use o formato 'tipo: descrição'." >&2
  exit 1
}
```

## Confira o que vai entrar, e não a pasta

Engano muito comum: o hook olha os arquivos da pasta, mas o commit leva o que está na **área de preparação**. Podem ser diferentes. Pegue a lista certa:

```bash
git diff --cached --name-only --diff-filter=ACM
```

E leia o conteúdo preparado de cada arquivo:

```bash
git show ":$arquivo"
```

O dois-pontos sem commit na frente significa "a versão que está preparada".

## Barrar segredos

```bash
#!/usr/bin/env bash
if git diff --cached -U0 | grep -E '^\+' | grep -qE 'AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY'; then
  echo "Parece haver uma credencial neste commit." >&2
  exit 1
fi
```

Ele olha só as linhas acrescentadas. Para uso sério, prefira ferramentas prontas, como o `gitleaks`, que conhecem centenas de formatos.

## Compartilhar com a equipe

A pasta `.git` não é versionada, então os hooks não acompanham o clone. Duas soluções:

```bash
git config core.hooksPath .githooks
```

Assim o Git usa uma pasta que **é** versionada. Cada pessoa roda o comando uma vez. A outra opção é a ferramenta `pre-commit`, que instala e atualiza verificações a partir de um arquivo de configuração.

## Hook não é segurança

Qualquer pessoa pula um hook local:

```bash
git commit --no-verify
```

E tudo bem: às vezes é necessário. O hook existe para dar uma resposta rápida, em segundos, no computador de quem escreve. A **garantia** fica no servidor, onde a pipeline repete as mesmas verificações e ninguém pula.

Mantenha os hooks rápidos. Se o `pre-commit` leva 40 segundos, em uma semana toda a equipe terá decorado o `--no-verify`.
