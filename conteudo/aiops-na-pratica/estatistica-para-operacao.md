Você não precisa de aprendizado de máquina para detectar a maior parte dos problemas. Três ideias de estatística resolvem muito, e todo mundo consegue explicar o resultado.

## Média e desvio-padrão

A média resume o centro. O desvio-padrão, o quanto os valores costumam se afastar dele. A nota de um ponto:

```text
z = (valor − média) ÷ desvio-padrão
```

O problema aparece com dados reais. Em `[100, 101, 99, 100, 900]`, a média é 260 e o desvio, 320. O 900 tem nota 2: **não** é apontado. O próprio pico inflou a régua que o mede.

## Mediana e MAD

A **mediana** é o valor do meio, depois de ordenar. No exemplo, 100.

O **MAD** é a mediana das distâncias até a mediana. As distâncias são `[0, 1, 1, 0, 800]`, e a mediana delas é 1.

```text
z robusto = 0,6745 × (valor − mediana) ÷ MAD
```

O 900 recebe nota 540. Ninguém vai deixar de vê-lo. A constante 0,6745 faz a nota ficar comparável à do desvio-padrão quando os dados seguem a curva normal.

| | Média e desvio | Mediana e MAD |
|---|---|---|
| um pico na janela | estraga | quase não muda |
| custo | baixo | um pouco maior |
| limite usual | 3 ou 4 | 3,5 a 6 |

O MAD pode ser **zero**, quando mais da metade dos valores é igual. Defina um mínimo que faça sentido para a medida.

## Percentis

Latência não é simétrica: há um piso e uma cauda longa. Trabalhe com o p95 ou o p99 de cada minuto, e aplique a detecção sobre essa série.

Um detalhe que engana muita gente: **não** faça média de percentis. O p99 de dez servidores não é a média dos dez p99. Junte os histogramas e calcule de novo.

## Persistência

Com nota maior que 3 e uma medida por minuto, até uma série perfeita gera alguns falsos por dia. Com 500 séries, são centenas. Exigir que o desvio **persista**, por exemplo 3 dos últimos 5 pontos, elimina quase todos.

## Faltou dado

Um buraco na série não é zero. Tratar como zero cria uma queda falsa. Ignorar esconde que a **coleta** parou. Trate as duas coisas em separado: pule o ponto no cálculo e tenha um alerta próprio para ausência de dados.

## O que alertar

Uma anomalia não é, sozinha, um problema. O tráfego dobrar em uma promoção é estranho e ótimo. Use a anomalia como **pista**, anexada ao alerta de objetivo violado, e não como motivo para acordar alguém.
