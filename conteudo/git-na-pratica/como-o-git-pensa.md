O Git guarda **fotos** do projeto. Cada commit é uma foto completa, com autor, data, mensagem e um apontador para a foto anterior.

## Três lugares

1. **Pasta de trabalho**: os arquivos que você edita.
2. **Área de preparação**: o que vai entrar na próxima foto. Você coloca lá com `git add`.
3. **Histórico**: as fotos tiradas com `git commit`.

O comando `git status` mostra o que está em cada lugar. Na dúvida, comece por ele.

## Por que existe a área de preparação

Ela permite montar um commit coerente mesmo que você tenha mexido em várias coisas. Corrigiu um erro e, no caminho, ajustou um texto? Faça dois commits:

```bash
git add src/calculo.py
git commit -m "Corrige arredondamento do frete"
git add README.md
git commit -m "Explica como rodar os testes"
```

Quem precisar desfazer a correção depois não perde o texto junto.

## Um branch é só um nome

Um branch aponta para um commit. Criar um não copia arquivos, por isso é instantâneo. Ao fazer um commit, o nome avança para a foto nova.

```bash
git switch -c ajuste-frete   # cria e entra
git switch main              # volta
git merge ajuste-frete       # traz o trabalho para a main
```

## O que nunca entra

Senhas, chaves e arquivos gerados. Liste-os no `.gitignore` **antes** do primeiro commit. Apagar um segredo num commit seguinte não resolve: ele continua no histórico. Se vazou, troque o segredo.
