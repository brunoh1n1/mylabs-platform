Este é o texto para guardar. Reúne as situações em que as pessoas travam e o caminho para sair de cada uma.

## Antes de tudo

```bash
git status
git log --oneline --graph --all -15
git branch seguranca
```

O `git status` diz se há uma operação pela metade e **como cancelar**. O branch `seguranca` permite voltar.

## "Fiz commit no branch errado"

Os commits estão na `main` e deveriam estar em `busca`, e você ainda não enviou:

```bash
git branch busca             # o novo nome aponta para cá
git reset --hard origin/main # a main volta ao que está no servidor
git switch busca
```

Se o commit deveria ir para um branch que **já existe**:

```bash
git switch busca
git cherry-pick main
git switch main
git reset --hard HEAD~1
```

## "O Git diz que os branches divergiram"

Os dois lados andaram. Olhe antes de escolher:

```bash
git log --oneline --left-right main...origin/main
```

As setas `<` são suas e as `>` são do servidor. Se os seus commits não foram enviados, `git rebase origin/main`. Na dúvida, `git merge origin/main`, que não reescreve nada.

## "Está no meio de alguma coisa"

| O `status` diz | Continuar | Cancelar |
|---|---|---|
| merge em andamento | `git commit` | `git merge --abort` |
| rebase em andamento | `git rebase --continue` | `git rebase --abort` |
| cherry-pick em andamento | `git cherry-pick --continue` | `git cherry-pick --abort` |
| bisect em andamento | `git bisect good` ou `bad` | `git bisect reset` |

## "Perdi meu trabalho"

```bash
git reflog
git stash list
git fsck --lost-found
```

O último procura commits soltos que nem o reflog mostra, como o conteúdo de um `stash` apagado.

## "Registrei um arquivo enorme"

Se foi no último commit e ainda não enviou:

```bash
git rm --cached video.mp4
git commit --amend --no-edit
```

Para arquivos grandes que precisam estar no projeto, conheça o Git LFS, que guarda o conteúdo à parte.

## "O arquivo aparece como alterado e eu não mexi"

Quase sempre são finais de linha diferentes entre Windows e Linux. Resolva para toda a equipe com um `.gitattributes`:

```text
* text=auto
*.sh text eol=lf
```

## Hábitos que evitam quase tudo

1. Um branch por tarefa, curto.
2. Commits pequenos e frequentes.
3. `git fetch` no começo do dia.
4. `git diff --staged` antes de cada commit.
5. Nunca `--force` em branch compartilhado.
6. Trabalho valioso sempre enviado, mesmo incompleto, em um branch seu.

O sexto hábito é também o seu backup. Um notebook pode ser perdido em um café. O branch no servidor continua lá.
