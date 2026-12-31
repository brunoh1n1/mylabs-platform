O histórico só tem valor se você souber fazer perguntas a ele. Aqui estão as perguntas mais comuns, cada uma com o seu comando.

## O que aconteceu recentemente?

```bash
git log --oneline -10
git log --oneline --graph --all
git log --stat -3
```

O `--graph` desenha os branches. O `--stat` mostra quais arquivos mudaram e quanto.

## O que esta pessoa fez, neste período, nesta pasta?

Os filtros se combinam:

```bash
git log --author=Bia --since="2 weeks ago" -- src/pagamento/
```

O `--` separa opções de caminhos. Use-o sempre que passar um caminho, para o Git não confundir o nome de um arquivo com o de um branch.

## O que mudou entre dois pontos?

```bash
git diff v1.1 v1.2 -- precos.py
git diff --stat v1.1 v1.2
git log --oneline v1.1..v1.2
```

O `diff` compara o conteúdo. O `log` com dois pontos lista os commits que estão no segundo e não no primeiro. Essa lista é a base das notas de uma versão.

Nas diferenças, as linhas com `-` saíram e as com `+` entraram. Uma linha alterada aparece duas vezes: a antiga e a nova.

## Por que esta linha está assim?

```bash
git blame -L 40,60 frete.py
git show a81f3c2
```

O `blame` mostra o último commit que tocou em cada linha. Se esse commit só mudou a formatação, ele não ajuda. Use `git blame -w`, que ignora espaços, ou siga a história da função inteira:

```bash
git log -L :calcular_frete:frete.py
```

O nome em inglês, "culpar", é infeliz. O uso certo é achar **contexto**. Quem escreveu a linha tinha um motivo, e a mensagem do commit deveria contá-lo.

## Quando este texto entrou ou saiu?

```bash
git log -S 'TAXA_FIXA' --oneline
git log -G 'taxa.*fixa' --oneline
```

O `-S` acha commits em que a **quantidade** de ocorrências mudou, ou seja, onde o texto foi criado ou removido. O `-G` aceita uma expressão regular e acha qualquer linha alterada que combine com ela.

É a forma mais rápida de descobrir quando uma configuração sumiu ou quando uma senha foi colocada no código.

## Como era este arquivo antes?

```bash
git show HEAD~5:config.yaml
git show v1.0:config.yaml > /tmp/antigo.yaml
```

Você lê a versão antiga sem alterar nada na sua pasta.

## E um arquivo que foi apagado?

```bash
git log --diff-filter=D --oneline -- relatorio.py
git restore --source=a81f3c2~1 relatorio.py
```

O primeiro acha o commit que apagou. O segundo recupera o arquivo a partir do commit **anterior** a ele, por isso o `~1`.

## Saída feita para programas

```bash
git log --format='%h;%an;%ad;%s' --date=short
git shortlog -sn --since="1 year ago"
```

Com o `--format`, o histórico vira uma tabela que você pode tratar com as ferramentas do terminal. O `shortlog -sn` conta commits por pessoa. Cuidado ao tirar conclusões: a quantidade de commits mede hábito, não contribuição.
