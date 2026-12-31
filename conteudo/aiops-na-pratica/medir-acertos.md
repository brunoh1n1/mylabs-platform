Sem medir, toda conversa sobre a automação vira opinião: quem gosta lembra dos acertos, e quem não gosta, dos erros.

## A matriz

Para uma pergunta de sim ou não, como "é incidente?":

| | Era incidente | Não era |
|---|---|---|
| **disse que sim** | verdadeiro positivo (VP) | falso positivo (FP) |
| **disse que não** | falso negativo (FN) | verdadeiro negativo (VN) |

```text
precisão  = VP ÷ (VP + FP)
cobertura = VP ÷ (VP + FN)
F1        = 2 × precisão × cobertura ÷ (precisão + cobertura)
```

A cobertura também é chamada de *recall* ou revocação. O F1 resume as duas e só é alto quando ambas são.

## Um exemplo

Em 1.000 alertas, 20 eram incidentes. O sistema apontou 30, dos quais 15 eram reais.

- precisão: 15 ÷ 30 = 50%;
- cobertura: 15 ÷ 20 = 75%;
- acerto geral: 98%.

O último número parece excelente e esconde que um em cada quatro incidentes passou.

## Qual importa mais?

Depende do custo de cada erro.

- **Acordar alguém:** precisão alta. Alarme falso destrói a confiança.
- **Lista para revisar pela manhã:** cobertura alta. Uma pessoa descarta o que sobra.
- **Agir sozinho:** precisão altíssima, e só em ações reversíveis.

## O ponto de corte

Muitos sistemas dão uma nota, e você escolhe a partir de qual valor avisar. Corte alto: poucos avisos, precisos. Corte baixo: muitos avisos, quase nada escapa.

Calcule as duas medidas para vários cortes e escolha com o time: "queremos pegar ao menos 90% dos incidentes. Entre os cortes que conseguem isso, qual tem a melhor precisão?".

Escolha o corte em um conjunto de casos e confira em **outro**. Ajustar e medir nos mesmos dados sempre parece melhor do que é.

## Quantos casos?

Com 10 casos, um acerto a mais muda 10 pontos. Com 100, muda 1. Comece com 50 e cresça a cada incidente. Garanta variedade: os comuns, os raros e os que já enganaram o sistema.

## Avaliar texto

Um resumo não é certo ou errado. Três caminhos, que se completam:

- **conferir fatos**: cita o serviço certo? A evidência existe? Dá para automatizar;
- **avaliação humana**, com uma lista curta de critérios e duas pessoas;
- **outro modelo como juiz**, útil para volume, desde que comparado antes com a opinião de pessoas.

E a pergunta final, feita a quem usou: "isto te ajudou?". Um botão com sim e não, no próprio alerta, vale mais que muitos relatórios.
