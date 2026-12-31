Quase tudo no Linux é texto: configuração, registro, saída de comando. Quem domina meia dúzia de filtros responde a perguntas que parecem exigir um programa inteiro.

## Primeiro, olhe o formato

Antes de filtrar, veja uma amostra. Você precisa saber o que separa as colunas e o que cada uma significa:

```bash
head -3 acesso.log
wc -l acesso.log
less acesso.log
```

No `less`, a barra `/` busca, `G` vai ao fim e `q` sai. Ele não carrega o arquivo inteiro na memória, por isso abre um registro de vários gigabytes sem travar. Um editor de texto não faria isso.

Para acompanhar um registro enquanto ele cresce:

```bash
tail -f /var/log/app.log
```

## Os filtros que valem ouro

| Programa | Para quê |
|---|---|
| `grep` | manter só as linhas que combinam |
| `cut` | recortar colunas com separador fixo |
| `sort` | ordenar |
| `uniq` | juntar linhas iguais **vizinhas** |
| `tr` | trocar ou apagar caracteres |
| `head`, `tail` | pegar o começo ou o fim |
| `wc` | contar linhas, palavras e bytes |

## A receita do "top 10"

Esta sequência responde a boa parte das perguntas de uma investigação:

```bash
cut -d' ' -f1 acesso.log | sort | uniq -c | sort -rn | head
```

Leia da esquerda para a direita: recorte a primeira coluna, ordene, conte repetições, ordene pela contagem e mostre as dez maiores. Troque o `-f1` e você descobre as páginas mais vistas, os códigos de resposta mais comuns ou os usuários mais ativos.

O primeiro `sort` não é enfeite. O `uniq` só compara cada linha com a **anterior**. Sem ordenar antes, repetições espalhadas são contadas em separado, e o resultado fica errado sem nenhum aviso.

## Opções do grep que você vai usar toda semana

```bash
grep -i erro app.log        # ignora maiúsculas e minúsculas
grep -v DEBUG app.log       # tudo, menos o que combina
grep -c ERRO app.log        # só a quantidade
grep -n timeout app.conf    # mostra o número da linha
grep -r senha ~/projeto     # procura em todos os arquivos da pasta
grep -C 3 Exception app.log # três linhas antes e três depois
```

A opção `-C` é preciosa em investigações: o erro raramente se explica sozinho, e a causa costuma estar logo acima dele.

## Cuidado com o ponto

No `grep`, o ponto significa "qualquer caractere". Buscar `10.0.0.1` também encontra `10a0b0c1` e, pior, `10.0.0.15`. Quando quiser o texto exato, use `-F`, e acrescente `-w` para casar a palavra inteira:

```bash
grep -Fw 10.0.0.1 acesso.log
```

## Quando o cut não dá conta

O `cut` trata cada espaço como um separador. Se as colunas são alinhadas com vários espaços, ele se perde. O `awk` agrupa os espaços seguidos e resolve:

```bash
df -h | awk '{print $5, $6}'
```

Você vai estudar o `awk` com calma no próximo módulo.

## Guarde uma cópia do que passou

O `tee` grava em um arquivo e, ao mesmo tempo, deixa o texto seguir adiante. É ótimo para registrar uma investigação sem perder o que aparece na tela:

```bash
grep ERRO app.log | tee erros.txt | wc -l
```

## Um método para não se perder

1. Escreva a pergunta em uma frase: "qual página mais falhou?".
2. Encontre as colunas que respondem a ela.
3. Filtre as linhas, depois recorte as colunas, depois conte.
4. Confira com uma amostra pequena, em que dê para contar à mão.

O quarto passo separa quem acha de quem sabe. Uma linha de comando errada também devolve um número, e ele parece tão confiável quanto o certo.
