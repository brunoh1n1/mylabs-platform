Dois recursos resolvem situações diárias: guardar um trabalho pela metade e resgatar algo que parecia perdido.

## stash: a gaveta

Você está no meio de uma mudança e surge uma correção urgente. O trabalho não está pronto para um commit. Guarde na gaveta:

```bash
git stash push -m "tela de busca pela metade"
git switch main
# ... faz a correção ...
git switch busca
git stash pop
```

O `pop` aplica o que estava guardado e o remove da gaveta. O `apply` aplica e mantém. Se houver conflito no `pop`, o Git **não** remove o item, e você pode tentar de novo.

```bash
git stash list
git stash show -p stash@{0}
git stash push -u          # inclui arquivos novos
git stash push -- frete.py # só este arquivo
```

Sem o `-u`, arquivos que o Git ainda não conhece ficam de fora. É um engano frequente.

Não use a gaveta como depósito. Itens de três semanas atrás ninguém sabe o que são. Se o trabalho vai demorar, crie um branch e faça um commit provisório.

## reflog: a caixa-preta

O Git anota cada vez que o `HEAD` se move: commits, trocas de branch, resets, rebases. Essa anotação é só sua e não vai para o servidor.

```bash
git reflog
a81f3c2 HEAD@{0}: reset: moving to HEAD~3
5d21b08 HEAD@{1}: commit: Valida o CEP
e77f0c1 HEAD@{2}: commit: Calcula o prazo
```

Leia de cima para baixo: o mais recente primeiro. O `HEAD@{1}` é onde você estava **antes** do último movimento. Para voltar:

```bash
git reset --hard HEAD@{1}
```

Ou, com mais cuidado, crie um branch naquele ponto e compare antes de decidir:

```bash
git branch resgate 5d21b08
git log --oneline main..resgate
```

## Apaguei um branch

Apagar um branch remove o **nome**, não os commits. Encontre o último commit no reflog e crie o nome de novo:

```bash
git branch busca 5d21b08
```

O próprio `git branch -D` mostra o código ao apagar. Olhe a saída do terminal antes de procurar em outro lugar.

## Até quando dá para resgatar

Commits sem nenhum nome apontando para eles ficam guardados por um tempo e depois são removidos em uma limpeza automática. Por padrão, o reflog mantém por 30 dias os que ficaram inalcançáveis. Percebeu o erro hoje, resolva hoje.

## O que não tem volta

- Edições que nunca passaram por `git add` nem por commit, descartadas com `restore` ou `reset --hard`.
- Arquivos não rastreados apagados com `git clean`.

A conclusão prática: **faça commits com frequência**. Um commit provisório em um branch seu não custa nada e coloca o trabalho sob a proteção do Git. Você pode arrumar tudo antes de mostrar aos outros.

## Se nada parece ajudar

1. Pare de digitar comandos. Cada tentativa a mais embaralha a situação.
2. Rode `git status`. Ele diz se há merge ou rebase em andamento e como cancelar.
3. Rode `git reflog` e ache o último ponto em que tudo estava bem.
4. Crie um branch ali. Com o trabalho seguro, resolva o resto com calma.
