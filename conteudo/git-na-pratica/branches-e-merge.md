Branches permitem que várias linhas de trabalho avancem sem que uma atrapalhe a outra. O segredo para sofrer pouco é entender o que o merge faz.

## Um branch por tarefa

```bash
git switch -c corrige-cep
git branch               # lista, com * no atual
git branch -d corrige-cep # apaga, só se já foi incorporado
```

O `-d` minúsculo protege você: ele se recusa a apagar um branch com trabalho que não está em outro lugar. O `-D` maiúsculo apaga mesmo assim.

Dê nomes que digam o assunto: `corrige-cep` ou `feature/exportar-csv`. Um branch chamado `teste2` não ajuda ninguém.

## Fast-forward: só avançar

```text
main:   A---B
             \
ajuste:       C---D
```

Se a `main` continua em B, juntar é trivial: o Git move o nome `main` para D. Não há commit novo nem chance de conflito.

## Merge verdadeiro

```text
main:   A---B-------E
             \
ajuste:       C---D
```

Agora os dois lados andaram. O Git compara três versões de cada arquivo: a de B, que é o ancestral comum, a de E e a de D. Se só um lado mudou um trecho, vale a mudança. Se os dois mudaram trechos diferentes, valem as duas. Se os dois mudaram o **mesmo** trecho de formas diferentes, há conflito.

O resultado é um commit com dois pais.

Algumas equipes preferem sempre criar esse commit, mesmo quando daria para só avançar, para que o histórico mostre que ali houve um conjunto de trabalho:

```bash
git merge --no-ff ajuste
```

## Antes de juntar, olhe

```bash
git log --oneline main..ajuste   # o que vai entrar
git diff main...ajuste           # o que mudou desde a separação
```

Repare nos **três** pontos do `diff`. Com eles, a comparação parte do ancestral comum e mostra só o trabalho do branch. É essa visão que aparece na página de um pull request.

## Branches longos doem

Quanto mais tempo um branch vive separado, mais o mundo muda em volta e maior o conflito no fim. Dois hábitos evitam a dor:

- Divida o trabalho em partes que caibam em poucos dias.
- Traga a `main` para o seu branch com frequência, com `git merge main`. Você resolve conflitos pequenos aos poucos, e não um gigante na véspera da entrega.

## Juntou, mas quebrou

O merge do Git compara texto e não entende o programa. Imagine que você mudou o nome de uma função enquanto outra pessoa, no branch dela, passou a chamar o nome antigo em um arquivo novo. Não há conflito, porque são arquivos diferentes, e o programa quebra.

Por isso os testes devem rodar **depois** de juntar, e não apenas em cada branch separado.
