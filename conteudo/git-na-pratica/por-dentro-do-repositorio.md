Este texto abre o capô. Não é preciso saber isto para usar o Git, mas quem entende estas ideias para de decorar comandos e consegue sair de qualquer enrascada.

## Tudo está em uma pasta

Quando você roda `git init`, nasce a pasta `.git`. O histórico inteiro mora ali. Apagar essa pasta transforma o projeto em uma pasta comum, sem passado. Copiá-la leva todo o histórico junto.

```bash
ls .git
```

Você verá, entre outros, `objects` com o conteúdo, `refs` com os nomes de branches e tags, `HEAD` com a posição atual e `config` com as configurações deste repositório.

## O identificador é o conteúdo

Cada commit tem um código como `4f2a91c...`. Ele é calculado a partir de tudo o que há no commit: os arquivos, o autor, a data, a mensagem e o commit anterior. Mude uma vírgula, e o código muda.

Duas consequências importantes:

- Um commit **nunca é alterado**. O que parece edição, como o `--amend`, cria um commit novo e abandona o antigo.
- Como cada commit inclui o código do anterior, mexer em um deles muda o código de **todos os seguintes**. Por isso reescrever histórico compartilhado causa tanta confusão.

## HEAD: você está aqui

O `HEAD` indica em que ponto você está. Normalmente aponta para um branch, e o branch aponta para um commit:

```text
HEAD → main → 4f2a91c → 9b03d7e → ...
```

Ao fazer um commit, o branch avança, e o `HEAD` vai junto.

Se você visitar um commit diretamente, com `git switch --detach 9b03d7e`, o `HEAD` aponta para ele sem passar por um branch. É o famoso *detached HEAD*. Nada quebrou: você está só olhando o passado. Se quiser trabalhar a partir dali, crie um branch:

```bash
git switch -c experimento
```

## Como apontar para commits

| Forma | Significa |
|---|---|
| `HEAD` | onde estou |
| `HEAD~1` | o anterior |
| `HEAD~3` | três para trás |
| `main` | o último da main |
| `v1.2` | o commit marcado com a tag |
| `4f2a91c` | um commit específico, bastam os primeiros caracteres |
| `main..ajuste` | o que `ajuste` tem e `main` não |

## Veja com os próprios olhos

```bash
git cat-file -p HEAD
git cat-file -p HEAD:README.md
```

O primeiro mostra um commit por dentro: a foto dos arquivos, chamada de *tree*, o commit pai, o autor e a mensagem. O segundo mostra o conteúdo de um arquivo naquele ponto.

## Configuração que vale a pena

```bash
git config --global user.name "Seu Nome"
git config --global user.email "voce@example.com"
git config --global init.defaultBranch main
git config --global pull.ff only
git config --global core.editor nano
```

O e-mail fica gravado em cada commit e **é público** se o repositório for público. O GitHub e o GitLab oferecem um endereço de privacidade para isso, no formato `noreply`.

O `pull.ff only` evita merges criados sem querer ao atualizar. Quando os dois lados andaram, o Git avisa, e você decide o que fazer.

Sem o `--global`, a configuração vale só para o repositório atual. É útil para usar o e-mail da empresa em um projeto e o pessoal em outro.
