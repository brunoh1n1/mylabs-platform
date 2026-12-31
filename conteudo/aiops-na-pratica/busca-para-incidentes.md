Dar ao modelo os textos certos junto com a pergunta é uma técnica conhecida como RAG, geração apoiada em busca. A parte que decide a qualidade é a **busca**, e ela funciona até sem modelo nenhum.

## TF-IDF, passo a passo

**TF**, a frequência no texto: quantas vezes a palavra aparece, dividido pelo total de palavras dele.

**IDF**, a raridade no conjunto:

```text
idf(palavra) = log(N ÷ textos que têm a palavra)
```

Com 10 roteiros: se está em todos, `log(1) = 0`. Se está em um, `log(10) ≈ 2,3`.

A nota de um texto é a soma, para cada palavra da pergunta, de `tf × idf`. É uma ideia dos anos 1970 e continua difícil de vencer em coleções pequenas. O **BM25**, usado por buscadores conhecidos, é uma versão refinada: limita o efeito da repetição e ajusta melhor pelo tamanho.

## Preparar o texto

- minúsculas e sem acentos: quem está com pressa digita "conexao";
- separar em palavras;
- descartar as muito curtas, como "de" e "o";
- **preservar** códigos: `ORA-12541` e `504` são as melhores pistas.

## Busca por significado

Um modelo de *embeddings* converte cada trecho em centenas de números. Textos com sentido parecido ficam próximos, e mede-se a distância pelo cosseno do ângulo entre eles.

Ela acha "o site está arrastando" em um roteiro que fala de "latência alta". Mas pode confundir `erro 503` com `erro 504`, que são quase iguais no sentido e muito diferentes na prática. Por isso os bons sistemas são **híbridos**.

## Dividir em trechos

Um roteiro de 20 páginas não deve ser entregue inteiro. Divida por **seção**, com o título junto, para o trecho fazer sentido sozinho. Dividir por número fixo de letras corta comandos ao meio.

Guarde com cada trecho: arquivo, seção, data da última revisão, serviço e dono.

## Usar no incidente

A melhor pergunta não é a que a pessoa digita. É o próprio alerta: nome, serviço e o molde do erro mais frequente. Busque sozinho, assim que o alerta dispara, e anexe os **três** melhores roteiros. Quem está de plantão já começa com eles na tela.

## Quando a busca falha

| Sintoma | Causa provável |
|---|---|
| nunca acha | o roteiro não existe: escreva-o |
| acha o antigo | falta apagar ou marcar textos vencidos |
| acha de outro serviço | falta filtrar por serviço |
| acha e o modelo ignora | trechos demais no pedido |

Uma lista das perguntas **sem resultado** é o melhor plano de documentação que você pode ter.
