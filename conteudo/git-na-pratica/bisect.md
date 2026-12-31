Procurar o commit que causou um defeito lendo todos eles é lento e sujeito a erro. O `git bisect` faz uma busca binária: testa o do meio e descarta metade dos suspeitos a cada resposta.

## À mão

```bash
git bisect start
git bisect bad              # o atual tem o defeito
git bisect good v1.0        # este funcionava
```

O Git coloca você no commit do meio. Teste e responda:

```bash
git bisect good    # ou bad
```

Repita até ele anunciar:

```text
e02c771 is the first bad commit
```

Para voltar ao ponto em que você estava:

```bash
git bisect reset
```

Não esqueça esse último. Sem ele, você continua visitando um commit antigo.

Se um commit do meio nem compila e não dá para avaliar, responda `git bisect skip`.

## Sozinho

Se um comando sabe responder, o Git faz tudo:

```bash
git bisect start HEAD v1.0
git bisect run ./testar.sh
```

O código de saída do script decide:

| Saída | Significa |
|---|---|
| `0` | bom |
| `1` a `124`, `126` e `127` | ruim |
| `125` | não dá para testar, pule |

Um script típico:

```bash
#!/usr/bin/env bash
python3 -c 'import calculo' 2>/dev/null || exit 125
python3 - <<'FIM'
import calculo
assert calculo.total([10, 5]) == 15
FIM
```

A primeira linha trata os commits que nem carregam: em vez de culpá-los, pula.

**Cuidado:** deixe o script **fora** do repositório ou ainda não registrado. O Git troca os arquivos a cada passo, e um script registrado mudaria junto.

## Escreva um teste bom

O bisect é tão confiável quanto o seu teste. Três cuidados:

1. Confirme que ele falha no commit ruim e passa no bom **antes** de começar.
2. Teste o defeito exato. "Todos os testes passam" pode falhar por outro motivo em algum ponto do caminho.
3. Defeitos que aparecem às vezes enganam a busca. Repita o teste várias vezes dentro do script e considere ruim se falhar em qualquer uma.

## Achou. E agora?

```bash
git show e02c771
git log -1 --format='%an %ad' e02c771
```

Leia a mensagem e a mudança. Quase sempre, a causa fica evidente, porque você reduziu um projeto inteiro a poucas linhas. Então:

- Corrija com um commit novo, ou reverta se a mudança não faz falta.
- Transforme o script em um **teste permanente**. O defeito que voltou uma vez pode voltar outra.

## Por que commits pequenos ajudam tanto

Se o commit culpado tem 15 linhas, você está a um minuto da causa. Se tem 3.000, a busca só trocou um palheiro grande por um médio. E se metade dos commits não funciona, o `skip` vira regra, e a busca perde precisão. As recomendações do módulo 2 se pagam aqui.
