Ninguém decora todas as opções de todos os comandos. Quem trabalha bem no terminal sabe **descobrir rápido** o que precisa. Este texto mostra como.

## Três níveis de ajuda

**1. O resumo.** Quase todo programa responde a `--help`:

```bash
tar --help | head -20
```

**2. O manual.** Mais completo, com exemplos no fim:

```bash
man ls
```

Dentro do manual, `/palavra` busca, `n` vai para a próxima ocorrência e `q` sai. As partes entre colchetes, como `ls [OPÇÃO]... [ARQUIVO]...`, são opcionais. As reticências indicam que você pode repetir.

**3. Que comando é este?** Alguns nomes são programas, outros fazem parte do próprio shell, outros são apelidos:

```bash
type cd ls ll
```

O `cd` é interno ao shell. Faz sentido: um programa separado não conseguiria mudar a pasta em que o seu shell está. Para comandos internos, a ajuda é `help cd`.

## Linhas que se completam sozinhas

A tecla **Tab** é a que mais economiza tempo. Ela completa comandos, pastas e arquivos. Além de rápida, serve de conferência: se o Tab não completa, o nome provavelmente não existe ou você está na pasta errada.

Outros atalhos que valem o esforço de aprender:

| Atalho | O que faz |
|---|---|
| `Ctrl` + `A` / `Ctrl` + `E` | vai para o começo ou o fim da linha |
| `Ctrl` + `W` | apaga a palavra anterior |
| `Ctrl` + `U` | apaga até o começo da linha |
| `Ctrl` + `R` | busca no histórico enquanto você digita |
| `Ctrl` + `C` | cancela o comando em andamento |
| `Ctrl` + `L` | limpa a tela |

## O histórico é uma ferramenta

```bash
history | tail -5
sudo !!
```

O `!!` repete o último comando. O segundo exemplo é um clássico: você esqueceu o `sudo` e só quer repetir a linha com ele.

Cuidado com senhas. Tudo o que você digita na linha de comando vai para o histórico, que fica gravado em um arquivo na sua pasta pessoal. Prefira programas que **perguntam** a senha a passá-la como opção.

## Redirecionar: a saída não precisa ir para a tela

Todo programa tem três canais: a entrada, a saída normal e a saída de erros. Você decide para onde cada um vai:

```bash
ls /etc > lista.txt         # grava, apagando o que havia
date >> lista.txt           # acrescenta no fim
ls /nao-existe 2> erros.txt # grava só os erros
ls /etc /nao-existe > tudo.txt 2>&1   # grava os dois juntos
```

O erro mais comum aqui é usar `>` querendo `>>`. O primeiro **zera** o arquivo antes de escrever, mesmo que o comando falhe logo depois.

O destino especial `/dev/null` descarta tudo o que recebe. É útil quando só interessa saber se o comando deu certo:

```bash
grep -q aluno /etc/passwd && echo "a conta existe"
```

## Encadear com critério

- `a ; b` roda `b` de qualquer jeito.
- `a && b` roda `b` só se `a` deu certo.
- `a || b` roda `b` só se `a` falhou.

A diferença importa muito. Compare:

```bash
cd /tmp/limpeza ; rm -rf *
cd /tmp/limpeza && rm -rf *
```

Se a pasta não existir, a primeira linha apaga tudo **na pasta em que você está**. A segunda não apaga nada. Use `&&` sempre que o segundo comando depender do primeiro.

## Um jeito seguro de experimentar

Antes de um comando que altera arquivos, faça a versão que só mostra. Troque `rm` por `ls`, ou coloque `echo` na frente:

```bash
echo rm *.tmp
```

O shell expande o curinga e imprime a linha final, sem executar nada. Esse hábito de dois segundos evita os piores acidentes.
