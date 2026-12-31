Integração contínua é juntar o trabalho de todos com frequência e verificar, a cada vez, se o conjunto funciona. A pipeline é a parte automática. O hábito de integrar é a parte humana.

## Um arquivo completo

Este é um fluxo do GitHub Actions, em `.github/workflows/ci.yml`:

```yaml
name: ci

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  teste:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
          cache: pip
      - run: pip install -r requirements.txt
      - run: make teste

  publicar:
    needs: teste
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: make publicar
        env:
          TOKEN: ${{ secrets.TOKEN_DE_PUBLICACAO }}
```

## As peças

- **`on`**: quando roda. Aqui, em pull requests e nos envios para a main. Sem o filtro de branch, um pull request aberto a partir de um branch do próprio repositório rodaria duas vezes.
- **`jobs`**: cada um em uma máquina nova e limpa. Nada passa de um para outro sozinho.
- **`needs`**: cria a ordem. Sem ele, os dois jobs começam juntos.
- **`if`**: condição para rodar.
- **`timeout-minutes`**: o padrão é de 6 horas. Um teste travado consumiria a sua cota inteira.
- **`uses`** chama uma ação pronta, e **`run`** executa um comando.

No GitLab, no Jenkins e em outros, mudam as palavras, mas não as ideias.

## Passar arquivos entre jobs

Como cada job começa do zero, o que um produz precisa ser guardado para o outro:

```yaml
- uses: actions/upload-artifact@v7
  with: {name: pacote, path: saida/}
```

E, no job seguinte, `actions/download-artifact`. Isso garante algo importante: publica-se **o mesmo arquivo que foi testado**, e não outro gerado de novo.

## Várias versões de uma vez

```yaml
strategy:
  matrix:
    python: ["3.12", "3.13"]
```

O job roda uma vez para cada valor, em paralelo.

## Rápida o bastante

Se a pipeline leva 40 minutos, as pessoas param de esperar por ela. Mire em menos de dez.

1. Coloque primeiro o que é rápido e falha mais: formatação e sintaxe.
2. Guarde as dependências em cache.
3. Rode em paralelo o que não depende um do outro.
4. Cancele a execução antiga quando chega um envio novo:

```yaml
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
```

Não use esse cancelamento no job que publica. Interromper uma publicação no meio é pior que esperar.

## Quando ela falha

Pipeline vermelha na main é prioridade da equipe. Se todos se acostumam com o vermelho, ela deixa de avisar qualquer coisa. Teste que falha às vezes, sem motivo, deve ser consertado ou removido no mesmo dia: ele ensina as pessoas a clicar em "rodar de novo" sem ler.
