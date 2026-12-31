Scripts falham de um jeito traiçoeiro: continuam rodando. Um comando dá errado, o próximo trabalha com lixo, e o estrago aparece longe da causa. Estas são as armadilhas que mais custam caro.

## Continuar depois do erro

```bash
cd /srv/temporario
rm -rf ./*
```

Se o `cd` falha, o `rm` roda onde você estava. A proteção é uma linha no começo:

```bash
set -euo pipefail
```

- `-e` encerra quando um comando falha.
- `-u` trata variável não definida como erro.
- `-o pipefail` faz o pipe falhar se **qualquer** etapa falhar, e não só a última.

O `-u` sozinho já evitou desastres. Em `rm -rf "$PASTA/dados"`, se `PASTA` estiver vazia, o comando vira `rm -rf /dados`. Com `-u`, o script para antes.

O `-e` tem exceções: não age dentro de uma condição `if` nem antes de `&&` e `||`. Quando a falha é esperada, diga isso:

```bash
grep -c ERRO app.log || true
```

O `grep` devolve 1 quando não encontra nada, o que, para o `-e`, parece um erro.

## Curinga sem resultado

```bash
for f in *.csv; do processar "$f"; done
```

Se não há nenhum CSV, o laço roda **uma vez** com o texto `*.csv`. Duas saídas:

```bash
shopt -s nullglob                 # curinga vazio some
[[ -e $f ]] || continue           # ou confira dentro do laço
```

## O pipe que esquece variáveis

```bash
total=0
cat lista.txt | while read -r n; do total=$((total + n)); done
echo "$total"      # imprime 0
```

Cada parte de um pipe roda em um processo separado, e o `total` alterado ali some no fim. Redirecione o arquivo em vez de usar pipe:

```bash
while read -r n; do total=$((total + n)); done < lista.txt
```

## Arquivo temporário previsível

`/tmp/saida.txt` pode já existir, ser de outra pessoa ou ser usado por duas execuções ao mesmo tempo. Use `mktemp`, e garanta a limpeza com `trap`:

```bash
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT
```

O `trap ... EXIT` roda na saída, tenha o script terminado bem ou mal.

## Gravar por cima do que se lê

```bash
sort lista.txt > lista.txt
```

O `>` zera o arquivo antes de o `sort` ler. Resultado: arquivo vazio. Grave em um temporário e troque com `mv`, ou use `sort -o lista.txt lista.txt`.

## Deixe a máquina revisar

O **ShellCheck** lê o script e aponta quase tudo que está nesta página, com explicação:

```bash
shellcheck backup.sh
```

Ele está instalado no laboratório. Use-o antes de cada entrega, como quem passa o corretor ortográfico.

E quando o script não faz o que você espera, rode com `-x`. Ele mostra cada comando com os valores já trocados:

```bash
bash -x ./backup.sh /srv/loja
```

## Quando não usar shell

Se o script precisa de listas dentro de listas, de contas com casas decimais ou de conversar com uma API e tratar a resposta, escreva em Python. O shell é ótimo para **ligar programas**, e péssimo para processar dados complexos.
