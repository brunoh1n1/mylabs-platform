O medo de perder trabalho faz muita gente copiar a pasta antes de usar o Git. Não precisa. Basta saber **onde** está o que se quer desfazer.

## Ainda não fiz commit

**Editei um arquivo e quero a versão anterior de volta:**

```bash
git restore frete.py
```

Atenção: a sua edição some de verdade, porque nunca foi registrada. O Git só protege o que já entrou em um commit ou, ao menos, passou pelo `git add`.

**Coloquei na preparação um arquivo errado:**

```bash
git restore --staged notas.txt
```

O arquivo sai da preparação, e a edição continua na pasta.

**Quero ver o que há de novo e apagar os arquivos não rastreados:**

```bash
git clean -nd    # só mostra
git clean -fd    # apaga
```

Rode sempre o primeiro antes do segundo.

## Fiz commit, mas não enviei

**A mensagem saiu errada ou esqueci um arquivo:**

```bash
git add esquecido.py
git commit --amend
```

**Quero desfazer o último commit e manter as mudanças:**

```bash
git reset HEAD~1          # mudanças voltam para a pasta
git reset --soft HEAD~1   # mudanças continuam preparadas
```

**Quero jogar fora o commit e as mudanças:**

```bash
git reset --hard HEAD~1
```

O `--hard` também descarta edições não registradas que estejam na pasta. Rode `git status` antes. Se houver algo pendente que valha a pena, guarde com o `git stash`.

## Já enviei

Outras pessoas têm esse commit. Se você reescrever a história, a delas passa a divergir da sua, e a confusão se espalha. Responda com um commit novo:

```bash
git revert a81f3c2
```

O `revert` aplica a mudança contrária e registra. O histórico mostra que algo entrou, deu errado e foi retirado, o que é informação útil.

Para reverter vários de uma vez, do mais novo para o mais antigo:

```bash
git revert --no-edit HEAD~3..HEAD
```

E para reverter um commit de **merge**, é preciso dizer qual lado manter. Quase sempre é o primeiro:

```bash
git revert -m 1 9c2e4f0
```

## Resumo para colar na parede

| Situação | Comando | Destrói trabalho? |
|---|---|---|
| descartar edição | `git restore ARQ` | sim, a edição |
| tirar da preparação | `git restore --staged ARQ` | não |
| corrigir o último commit | `git commit --amend` | não |
| desfazer commit local | `git reset HEAD~1` | não |
| descartar commit local | `git reset --hard HEAD~1` | sim, mas há o reflog |
| desfazer commit enviado | `git revert COMMIT` | não |

## Nomes antigos

Em textos mais velhos você verá `git checkout` fazendo quase tudo: trocar de branch, descartar edições e visitar commits. Desde 2019, o Git separou essas funções em `switch`, para branches, e `restore`, para arquivos. O antigo continua funcionando, mas os novos deixam claro o que vai acontecer.
