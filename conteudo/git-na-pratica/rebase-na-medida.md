O rebase divide opiniões porque é poderoso e fácil de usar na hora errada. Com uma regra simples, ele vira um aliado.

## Merge ou rebase?

Você está em `busca`, e a `main` recebeu novidades. Há duas formas de se atualizar:

```bash
git merge main     # cria um commit que une os dois lados
git rebase main    # refaz os seus commits em cima da main atual
```

```text
antes:   A---B---E  main          depois do rebase:   A---B---E  main
              \                                                 \
               C---D  busca                                      C'--D'  busca
```

O conteúdo final é igual. Muda a história contada: o merge registra o que aconteceu, e o rebase conta uma versão linear, mais fácil de ler.

Repare nas marcas em `C'` e `D'`. São commits **novos**, com outro identificador. Os antigos ficam sem nome e somem com o tempo.

## A regra de ouro

> Não faça rebase de commits que outras pessoas já estão usando.

Se alguém baseou trabalho em `D` e você o trocou por `D'`, essa pessoa fica com uma história que não existe mais. Ao sincronizar, os commits aparecem duplicados e os conflitos se repetem.

No seu próprio branch, antes de alguém trabalhar nele, fique à vontade.

## Conflito durante o rebase

O Git reaplica um commit por vez e pode parar em cada um:

```bash
# resolva o arquivo
git add precos.txt
git rebase --continue
```

As saídas de emergência são `git rebase --abort`, que volta ao começo, e `git rebase --skip`, que pula o commit atual. Lembre: aqui, `ours` é o destino e `theirs` é o seu commit.

Se os mesmos conflitos se repetem em muitos commits, desista e use o merge. Você resolve uma vez só.

## Depois do rebase, o push é recusado

O servidor tem os commits antigos, e os seus são outros. É preciso forçar, mas nunca com `--force` puro:

```bash
git push --force-with-lease
```

O `--force` sobrescreve o que estiver lá, inclusive o commit que a sua colega enviou há cinco minutos. O `--force-with-lease` só sobrescreve se o servidor estiver como você viu pela última vez.

Proteja a `main` no servidor para que ninguém consiga forçar nela, nem por engano.

## Commits que se arrumam sozinhos

Você está com três commits prontos e nota um erro no primeiro. Em vez de criar um commit "ajuste" e arrumar depois à mão:

```bash
git commit --fixup=1c9d4aa
git rebase -i --autosquash main
```

O Git já coloca a correção no lugar certo da lista e a junta ao commit original.

## Quando o rebase não vale a pena

Em um branch com muitos commits antigos e muitos conflitos, o ganho estético não paga o esforço. Muitas equipes resolvem de outro jeito: ao aceitar um pull request, usam *squash and merge*, que transforma o branch inteiro em um único commit na `main`. Seu histórico provisório pode ser uma bagunça, e a `main` continua limpa.
