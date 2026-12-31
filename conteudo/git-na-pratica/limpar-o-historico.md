Às vezes, é preciso remover um arquivo de todo o passado: um segredo, um vídeo de 2 GB, dados pessoais. O Git permite, com um custo alto. Entenda antes de fazer.

## O que muda

Remover algo do commit número 3 altera o 3 e, como cada um depende do anterior, **todos os seguintes**. Os identificadores mudam. Para o Git, é outro repositório.

Por isso, antes:

1. A credencial já foi trocada?
2. A equipe inteira foi avisada e enviou o que tinha pendente?
3. Existe uma cópia de segurança? `git clone --mirror` faz uma completa.

## A ferramenta recomendada

O `git filter-repo` é rápido e seguro. Precisa ser instalado à parte:

```bash
git filter-repo --invert-paths --path .env
git filter-repo --replace-text segredos.txt
```

O primeiro remove o arquivo de todos os commits. O segundo troca textos dentro dos arquivos. Cada linha de `segredos.txt` tem o que procurar e, se quiser, o que colocar no lugar:

```text
minha-senha-antiga==>REMOVIDO
```

## A que já vem com o Git

O `git filter-branch` é antigo e lento, e a própria documentação recomenda o anterior. Ainda assim, funciona em repositórios pequenos e está sempre à mão. É o que você usará no laboratório:

```bash
git filter-branch --index-filter \
  'git rm --cached --ignore-unmatch .env' \
  --prune-empty --tag-name-filter cat -- --all
```

Lendo por partes:

- `--index-filter` roda o comando em cada commit, só na área de preparação, sem gravar arquivos na pasta.
- `--ignore-unmatch` evita erro nos commits em que o arquivo não existe.
- `--prune-empty` descarta commits que ficaram vazios.
- `--tag-name-filter cat` refaz também as tags.
- `-- --all` vale para todos os branches.

## Ainda está aqui

Depois da reescrita, os commits antigos continuam no seu disco: o `filter-branch` guarda uma cópia em `refs/original`, e o reflog ainda aponta para eles. Para apagar de fato:

```bash
git for-each-ref --format='%(refname)' refs/original | xargs -r -n1 git update-ref -d
git reflog expire --expire=now --all
git gc --prune=now
```

**Este é o ponto sem volta.** Confira o resultado antes.

## Confira

```bash
git log --all --oneline -- .env       # nada
git grep 'minha-senha' $(git rev-list --all)   # nada
```

## E no servidor?

```bash
git push --force --all
git push --force --tags
```

Mesmo assim, restam cópias: clones de colegas, *forks*, e versões guardadas pela própria plataforma, que podem continuar acessíveis para quem tem o endereço do commit. O GitHub e o GitLab têm um pedido específico ao suporte para limpar isso.

E cada pessoa precisa **clonar de novo**. Se alguém fizer `git pull` no clone antigo e enviar, todos os commits com o segredo voltam. É o jeito mais comum de a limpeza fracassar.

A conclusão é sempre a mesma: trocar a credencial é obrigatório, e limpar o histórico é um complemento.
