Investigar é responder a perguntas em ordem, com provas, e admitir o que não se sabe. Não é procurar "algo estranho" em cem mil linhas.

## As perguntas

1. O que disparou a suspeita? É real?
2. Quando começou?
3. Por onde entraram?
4. Com qual identidade?
5. O que fizeram? Até onde foram?
6. Deixaram um jeito de voltar?
7. O que levaram?

A ordem é prática: cada resposta reduz o espaço de busca da próxima. Com o IP, você acha a conta. Com a conta, os comandos. Com os comandos, os arquivos.

## Pontos de apoio

Parta de um fato confirmado e amplie nas duas direções do tempo:

```bash
grep -n 'Accepted' auth.log | grep 203.0.113.45     # o fato
sed -n '5210,5260p' auth.log                        # o que veio em volta
```

Um indicador leva a outro. O mesmo IP em outros servidores? A mesma conta em horários estranhos? O mesmo arquivo em outra máquina?

## Raro é interessante

Ataques automatizados são barulhentos e, em geral, inofensivos. Todo servidor exposto recebe milhares de tentativas por dia. O que importa costuma aparecer **uma vez**:

```bash
# contas que entraram poucas vezes
grep Accepted auth.log | awk '{print $9}' | sort | uniq -c | sort -n | head
```

Compare também com o normal: de onde a Ana costuma entrar? Às 3h da manhã de domingo?

## Preserve antes de mexer

A ordem de volatilidade diz o que se perde primeiro:

1. memória, processos e conexões;
2. arquivos temporários;
3. disco;
4. registros enviados para fora.

Se puder, tire uma imagem do disco e da memória antes de desligar. Desligar apaga a memória, e é lá que podem estar a chave, o programa sem arquivo e a conexão aberta. Isolar da rede costuma ser melhor que desligar.

Calcule a soma SHA-256 de cada prova coletada e anote quem coletou, quando e como. Se o caso chegar à justiça, essa cadeia de custódia faz diferença.

## Não confie na máquina

Em um sistema invadido, o `ps`, o `ls` e o `netstat` podem ter sido trocados para esconder o invasor. Trabalhe em uma **cópia**, a partir de um sistema limpo. Compare os programas com os do pacote original:

```bash
debsums -c
```

## Escreva separando fato de suposição

> **Fato:** às 03:14:22 UTC, `deploy` entrou a partir de 203.0.113.45, com senha.
>
> **Suposição:** a senha foi descoberta por tentativa, dadas as 140 falhas nos quatro minutos anteriores.
>
> **Não sabemos:** se houve cópia de dados. Não há registro de saída de rede.

A terceira parte é a mais difícil de escrever e a mais honesta. Ela também mostra o que precisa melhorar.
