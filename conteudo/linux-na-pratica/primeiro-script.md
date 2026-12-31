Um script transforma o que você sabe fazer em algo que qualquer pessoa da equipe consegue repetir. Este texto cobre as peças que aparecem em quase todos.

## A primeira linha

```bash
#!/usr/bin/env bash
```

Ela se chama *shebang* e diz qual interpretador usar. Dê permissão de execução com `chmod +x script.sh` e rode com `./script.sh`. O `./` é necessário porque a pasta atual não faz parte do `PATH`, e isso é proposital: evita que você rode por engano um falso `ls` deixado ali.

## Variáveis

```bash
nome="Ana Lima"
echo "Olá, $nome"
hoje=$(date +%F)
total=$((3 * 7))
```

Sem espaços em volta do `=`. O `$( )` captura a saída de um comando, e o `$(( ))` faz contas com números inteiros.

**Aspas duplas sempre.** Sem elas, o shell divide o valor nos espaços:

```bash
arquivo="relatório final.txt"
rm $arquivo      # tenta apagar "relatório" e "final.txt"
rm "$arquivo"    # apaga o arquivo certo
```

Aspas simples não expandem nada: `'$nome'` imprime `$nome` literalmente.

## Argumentos

```bash
./backup.sh /srv/loja 7
```

Dentro do script, `$1` é `/srv/loja` e `$2` é `7`. O `$#` conta os argumentos, e `"$@"` representa todos, preservando os espaços. Um valor padrão se escreve assim:

```bash
dias=${2:-30}
```

## Decidir

O `if` do shell não avalia uma expressão, ele **roda um comando** e olha se deu certo:

```bash
if grep -q ERRO app.log; then
  echo "há erros"
fi
```

Para comparações, o comando é `[[ ]]`:

| Teste | Verdadeiro quando |
|---|---|
| `[[ -f x ]]` | `x` é um arquivo |
| `[[ -d x ]]` | `x` é uma pasta |
| `[[ -z "$v" ]]` | a variável está vazia |
| `[[ "$a" == "$b" ]]` | os textos são iguais |
| `(( n > 10 ))` | comparação de números |

## Repetir

```bash
for arquivo in logs/*.log; do
  gzip "$arquivo"
done
```

Para ler linha por linha, use o `while`:

```bash
while IFS= read -r linha; do
  echo "servidor: $linha"
done < servidores.txt
```

O `IFS=` preserva os espaços do começo da linha, e o `-r` impede que barras invertidas sejam interpretadas. Não use `for linha in $(cat arquivo)`: ele divide em palavras, não em linhas.

## Funções

```bash
registrar() {
  echo "$(date +%T) $*"
}
registrar "começando"
```

Uma função dá nome a um passo. Se o script passou de uma tela, separe em funções: o nome explica o que o código faz.

## Validar primeiro

Comece todo script que altera algo conferindo o que recebeu:

```bash
if [[ $# -ne 1 || ! -d $1 ]]; then
  echo "uso: $0 PASTA" >&2
  exit 2
fi
```

O `>&2` manda a mensagem para o canal de erros. Assim ela não se mistura com o resultado quando alguém usa o seu script em um pipe.
