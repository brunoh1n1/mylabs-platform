Conflito não é sinal de que alguém errou. É o Git dizendo: "duas pessoas mudaram o mesmo trecho, e eu não vou adivinhar qual intenção vale".

## A cara de um conflito

```text
<<<<<<< HEAD
cafe-especial=20
=======
cafe=15
>>>>>>> promocao
```

De cima até `=======` está a versão do branch em que você está. De lá até `>>>>>>>`, a que está chegando. Tudo fora das marcas já foi resolvido pelo Git.

## Peça para ver o original

A versão comum, de antes das duas mudanças, quase sempre esclarece a intenção de cada lado. Ela não aparece por padrão, mas deveria:

```bash
git config --global merge.conflictStyle zdiff3
```

O conflito passa a ter um terceiro bloco:

```text
<<<<<<< HEAD
cafe-especial=20
||||||| 3c1a0de
cafe=20
=======
cafe=15
>>>>>>> promocao
```

Agora a história está completa. Era `cafe=20`. Um lado mudou o **nome**, o outro mudou o **preço**. A resposta correta não é nenhuma das duas: é `cafe-especial=15`.

## Passo a passo

1. `git status` lista os arquivos em conflito, em "both modified".
2. Abra cada um, entenda as duas intenções e escreva a versão final.
3. Apague as três ou quatro linhas de marcas. Confira se não sobrou nenhuma:

```bash
git diff --check
grep -rnE '^(<{7}|={7}|>{7})' .
```

4. Rode os testes.
5. Registre: `git add arquivo` e `git commit`.

Quer entender melhor o que cada lado fez naquele arquivo?

```bash
git log --merge --oneline -- precos.txt
```

Ele mostra só os commits, dos dois lados, que participam do conflito.

## Desistir é permitido

```bash
git merge --abort
```

Tudo volta ao estado anterior ao merge. Use quando perceber que precisa conversar com a outra pessoa antes. Uma conversa de dois minutos vale mais que uma hora adivinhando.

## Ficar com um lado inteiro

Às vezes, um lado está certo por completo. É comum em arquivos gerados, como listas de dependências travadas:

```bash
git checkout --ours arquivo      # a versão do branch atual
git checkout --theirs arquivo    # a versão que está chegando
```

Nesses arquivos gerados, melhor ainda é aceitar um lado e rodar de novo a ferramenta que os produz. Não tente resolver à mão.

Atenção: durante um **rebase**, os papéis se invertem. O `ours` passa a ser o branch de destino, e o `theirs`, o seu trabalho.

## Conflitos repetidos

Se você resolve sempre o mesmo conflito, o Git pode lembrar da solução:

```bash
git config --global rerere.enabled true
```

## Menos conflitos

- Mudanças pequenas e incorporadas logo.
- Formatação automática igual para todos, configurada no projeto.
- Arquivos grandes demais divididos por assunto. Se todo mundo mexe no mesmo arquivo de mil linhas, o problema não é o Git.
