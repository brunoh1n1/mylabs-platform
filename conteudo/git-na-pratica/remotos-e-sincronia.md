O Git é distribuído: cada pessoa tem o repositório inteiro, com todo o histórico. Os remotos são os pontos de encontro.

## Clonar

```bash
git clone git@github.com:equipe/loja.git
cd loja
git remote -v
```

O clone traz tudo e cria o apelido `origin` para o endereço de onde veio. Um repositório pode ter vários remotos. Em projetos abertos, é comum ter `origin` para a sua cópia e `upstream` para o original.

## O que é origin/main

Existem três coisas parecidas, e confundi-las é a origem de muita dor:

- `main`: o branch na **sua** máquina.
- a `main` **no servidor**, que você não vê diretamente.
- `origin/main`: a **última notícia** que você teve da main do servidor.

O `origin/main` só muda quando você se comunica com o servidor. Se faz três dias que não roda `git fetch`, ele mostra a situação de três dias atrás.

## Buscar e juntar

```bash
git fetch
git status -sb
git log --oneline main..origin/main   # o que falta receber
git log --oneline origin/main..main   # o que falta enviar
```

O `fetch` nunca altera os seus arquivos. Rode quantas vezes quiser. Depois escolha:

```bash
git merge origin/main     # une as histórias
git rebase origin/main    # coloca os seus commits por cima
```

O `git pull` faz `fetch` e junta em seguida. Com a configuração `pull.ff only`, ele só avança quando é trivial e, do contrário, para e deixa você decidir.

## Enviar

```bash
git push -u origin corrige-cep
```

O `-u` liga o branch local ao do servidor. Depois disso, basta `git push`.

## O envio foi recusado

```text
! [rejected]  main -> main (fetch first)
```

O servidor tem commits que você não tem. Se ele aceitasse, os da outra pessoa sumiriam. A solução:

```bash
git fetch
git rebase origin/main
# rode os testes
git push
```

A tentação de usar `--force` é grande e é o pior caminho: apaga da main o trabalho da outra pessoa. Se isso já aconteceu, não entre em pânico. Quem enviou ainda tem os commits na própria máquina, e basta que envie de novo.

## Limpeza

```bash
git push origin --delete corrige-cep   # apaga no servidor
git fetch --prune                      # esquece branches que já não existem lá
git branch --merged main               # locais já incorporados
```

## HTTPS ou SSH?

Os dois funcionam. Com SSH, você usa a sua chave. Com HTTPS, usa um token, porque as plataformas não aceitam mais a senha da conta. Guarde o token em um gerenciador de credenciais e **nunca** dentro do endereço do remoto: `https://TOKEN@github.com/...` fica gravado em texto puro no `.git/config` e aparece no `git remote -v`.
