O objetivo de um teste não é aumentar uma porcentagem. É permitir que você mude o código na sexta-feira e durma bem.

## Um teste por comportamento

```python
import unittest
from src.frete import frete


class TesteFrete(unittest.TestCase):
    def test_gratis_a_partir_de_200(self):
        self.assertEqual(frete(200), 0)

    def test_cobra_abaixo_de_200(self):
        self.assertEqual(frete(199.99), 15)

    def test_recusa_valor_negativo(self):
        with self.assertRaises(ValueError):
            frete(-1)
```

O nome conta a regra. Quando falhar, a mensagem "test_gratis_a_partir_de_200" já diz o que quebrou, sem precisar abrir o arquivo.

```bash
python3 -m unittest discover -s testes -t . -v
```

## Onde os defeitos se escondem

Para cada regra, percorra esta lista:

- **Limites:** o valor exato, um antes e um depois. Trocar `>=` por `>` é o defeito mais comum que existe.
- **Vazio:** lista sem itens, texto em branco, nenhum argumento.
- **Zero e negativo.**
- **Repetido:** o mesmo item duas vezes.
- **Erros:** a entrada inválida é recusada, e com a mensagem certa?
- **Dinheiro:** `0.1 + 0.2` não dá `0.3` em ponto flutuante. Use centavos inteiros ou `Decimal`.

## Teste o que se vê, não como foi feito

Um teste que confere "a função interna `_calcular` foi chamada duas vezes" quebra a cada reorganização, mesmo com tudo funcionando. Teste pela porta da frente: dada esta entrada, sai este resultado.

A pergunta é: se eu reescrever tudo por dentro, sem mudar o comportamento, o teste continua verde? Se não, ele está preso a detalhes.

## Independentes e repetíveis

Cada teste cria o que precisa e não depende da ordem. Os inimigos são conhecidos:

| Inimigo | Saída |
|---|---|
| data e hora atuais | passe a data como argumento |
| números aleatórios | fixe a semente |
| rede | troque por uma versão falsa |
| arquivos deixados por outro teste | pasta temporária por teste |

Repare no primeiro. Uma função que chama `date.today()` por dentro só pode ser testada "hoje". Uma que **recebe** a data pode ser testada em qualquer dia, inclusive 29 de fevereiro.

## Cobertura

A cobertura diz quais linhas rodaram durante os testes. É útil para achar o que **ninguém** testou. Não diz se o teste conferiu alguma coisa: um teste sem nenhuma verificação também cobre linhas.

Melhor pergunta: se alguém introduzir um defeito aqui, algum teste falha? Faça a experiência. Troque um sinal, rode e veja. Existem ferramentas que automatizam isso, os *testes de mutação*.

## Defeito encontrado vira teste

Antes de corrigir, escreva um teste que reproduza o defeito e veja-o **falhar**. Depois corrija e veja-o passar. Você prova que entendeu a causa, prova que corrigiu e garante que não volta.
