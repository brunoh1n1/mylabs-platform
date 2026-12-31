O rebase interativo é uma lista de tarefas. Você escreve o plano, e o Git o executa. Vale praticar algumas vezes até perder o receio.

## Abrindo a lista

```bash
git rebase -i main
```

O editor mostra os seus commits, do **mais antigo para o mais novo**, ao contrário do `git log`:

```text
pick 1c9d4aa Cria a exportação em CSV
pick 77b0e19 ajuste
pick a81f3c2 print de debug
pick 5d21b08 testes
```

## As palavras

| Palavra | Efeito |
|---|---|
| `pick` | mantém como está |
| `reword` | mantém e permite reescrever a mensagem |
| `squash` | junta com o anterior e une as mensagens |
| `fixup` | junta com o anterior e descarta a mensagem |
| `edit` | para naquele commit, para você alterá-lo |
| `drop` | descarta |

Você também pode trocar a ordem das linhas. O plano a seguir deixa dois commits limpos:

```text
pick   1c9d4aa Cria a exportação em CSV
fixup  77b0e19 ajuste
drop   a81f3c2 print de debug
reword 5d21b08 testes
```

Ao salvar e sair, o Git executa linha por linha. No `reword`, ele abre o editor de novo para a mensagem.

No laboratório, o editor é o `nano`: `Ctrl` + `O` e Enter salvam, `Ctrl` + `X` sai.

## Dividir um commit grande

Marque-o com `edit`. Quando o Git parar nele:

```bash
git reset HEAD~1        # desfaz o commit, mantém as mudanças
git add -p              # escolha a primeira parte
git commit -m "Primeira parte"
git add -A
git commit -m "Segunda parte"
git rebase --continue
```

## Conferir que nada mudou

Arrumar o histórico não deve alterar o resultado final. Marque o ponto de partida antes e compare depois:

```bash
git branch antes
git rebase -i main
git diff antes          # vazio: o conteúdo é o mesmo
git branch -D antes
```

Se você usou `drop`, a diferença mostrará exatamente o que foi descartado. Esse branch de segurança custa nada e tira todo o medo da operação.

## cherry-pick: um commit só

```bash
git switch versao-1
git cherry-pick 9b03d7e
```

É a forma de levar uma correção para uma versão antiga que ainda recebe suporte. A opção `-x` acrescenta à mensagem o código do commit de origem, o que facilita rastrear depois:

```bash
git cherry-pick -x 9b03d7e
```

Como o `cherry-pick` cria uma cópia, a mesma mudança passa a existir em dois commits. Para levar **muitos** commits, prefira merge ou rebase.

## Uma boa sequência antes do pull request

1. `git fetch` para saber das novidades.
2. `git rebase origin/main` para partir do ponto atual.
3. `git rebase -i origin/main` para arrumar os commits.
4. Testes.
5. `git push`, ou `git push --force-with-lease` se já tinha enviado antes.

Quem vai revisar recebe uma história curta e em ordem. É uma gentileza que volta para você quando chega a sua vez de revisar.
