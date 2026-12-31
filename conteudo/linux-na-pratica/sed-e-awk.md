O `sed` troca texto e o `awk` calcula com colunas. Você não precisa saber tudo deles. Com o que está nesta página, resolve a maior parte dos casos reais.

## sed: buscar e trocar

```bash
sed 's/antigo/novo/' arquivo
```

O `s` é de substituir. Por padrão, troca só a **primeira** ocorrência de cada linha. Para todas, acrescente `g`:

```bash
sed 's/http:/https:/g' links.txt
```

Nada foi gravado: o resultado só apareceu na tela. Confira e, quando estiver certo, grave com `-i`. A forma abaixo guarda uma cópia do original com o final `.bak`:

```bash
sed -i.bak 's/http:/https:/g' links.txt
diff links.txt.bak links.txt
```

O `diff` mostra exatamente o que mudou. Faça disso um hábito.

Quando o texto tem barras, troque o separador para não precisar proteger cada uma:

```bash
sed 's|/var/www|/srv/site|' nginx.conf
```

Outros usos do dia a dia:

```bash
sed -n '10,20p' arquivo        # mostra da linha 10 à 20
sed '/^#/d' arquivo            # apaga comentários
sed '/^\[banco\]/,/^\[/s/porta=.*/porta=5433/' app.ini
```

O último só troca a porta **dentro da seção** `[banco]`. O trecho antes do `s` limita onde a troca vale.

## Restringir é segurança

Compare:

```bash
sed 's/80/8080/' app.conf
sed 's/^porta=80$/porta=8080/' app.conf
```

O primeiro transforma `tempo=180` em `tempo=18080`. O segundo só mexe na linha exata. Em troca automática, seja específico: use as âncoras `^` e `$`.

## awk: uma planilha no terminal

O `awk` lê cada linha, divide em colunas e roda o que está entre chaves. `$1` é a primeira coluna, `$NF` é a última e `$0` é a linha toda.

```bash
awk '{ print $1, $NF }' acesso.log
awk -F: '{ print $1 }' /etc/passwd
```

O `-F` define o separador. Antes das chaves, você pode colocar uma condição:

```bash
awk '$9 >= 500 { print $7 }' acesso.log
awk 'NR > 1' vendas.csv          # pula o cabeçalho
```

## Somar e agrupar

Aqui está o verdadeiro ganho. Suponha um CSV com data, loja e valor:

```bash
awk -F, 'NR > 1 { soma[$2] += $3 } END { for (l in soma) print l, soma[l] }' vendas.csv
```

`soma` é uma tabela indexada pelo nome da loja. Para cada linha, o valor é acumulado na loja certa. O bloco `END` roda uma vez, depois da última linha, e imprime os totais. Trocando a coluna, você soma por mês, por vendedor ou por servidor.

A média segue a mesma ideia:

```bash
awk '{ s += $NF; n++ } END { if (n) print s / n }' tempos.log
```

O `if (n)` evita a divisão por zero quando o arquivo está vazio.

## Formatar a saída

O `printf` controla casas decimais e alinhamento:

```bash
awk -F, 'NR > 1 { t += $3 } END { printf "Total: R$ %.2f\n", t }' vendas.csv
```

## Quando parar

Se o seu `awk` passou de meia dúzia de linhas, escreva em Python. O CSV do mundo real tem campos entre aspas com vírgulas dentro, e o `awk` não percebe. Ferramenta boa é a que a próxima pessoa consegue ler.
