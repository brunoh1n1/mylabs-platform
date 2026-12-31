A primeira varredura de qualquer sistema assusta: centenas de falhas, dezenas em vermelho. Ninguém corrige tudo. O trabalho é escolher a ordem.

## Os identificadores

Cada falha pública tem um código **CVE**, como `CVE-2021-44228`, e uma nota **CVSS** de 0 a 10. A nota mede a gravidade **em tese**, sem saber nada do seu ambiente. Uma nota 9,8 em um servidor isolado e desligado da rede é menos urgente que uma 7,5 na página de entrada.

## Três perguntas melhores

**1. Está sendo explorada?** A agência americana CISA mantém o catálogo **KEV**, com falhas de uso comprovado em ataques reais. São uma pequena fração de todas as conhecidas. Se está ali e você a tem, é para hoje.

**2. Vai ser explorada?** O **EPSS** estima, de 0 a 1, a chance de exploração nos próximos 30 dias. A grande maioria das falhas tem valor baixíssimo.

**3. Alcança você?** O sistema é exposto à internet? O trecho vulnerável chega a ser executado? Que dados estão ali?

## Uma fila simples

| Situação | Prazo |
|---|---|
| no KEV e exposta | 24 a 48 horas |
| no KEV e interna, ou EPSS alto e exposta | 7 dias |
| gravidade alta, sem sinal de exploração | 30 dias |
| o resto | na atualização de rotina |

O prazo exato depende da empresa. O que importa é estar **escrito** e ser cumprido.

## Comparar versões

"Corrigida em 2.10.0". Você tem a 2.9.4. Está vulnerável? Sim, e comparar como texto erraria, porque `"2.10" < "2.9"` em ordem alfabética. Compare os números:

```python
def v(texto):
    return tuple(int(x) for x in texto.split("."))


v("2.9.4") < v("2.10.0")  # True
```

No shell, `sort -V` entende versões.

Atenção às distribuições: o Debian corrige a falha **sem** mudar o número principal, e a versão fica como `2.9.4-1+deb13u2`. Uma varredura ingênua acusaria um falso problema. Boas ferramentas consultam a base da própria distribuição.

## Quando não há correção

- Desligar a funcionalidade afetada.
- Restringir o acesso pela rede.
- Uma regra no firewall de aplicação, como medida **temporária**.
- Vigiar com uma detecção específica.

Registre a decisão, o motivo e a data para rever.

## Verifique que corrigiu

Atualizou a biblioteca e não reiniciou o serviço? A versão antiga continua na memória. Refaça a varredura **depois** e feche o item só com a prova.

## Recebendo avisos de fora

Publique um arquivo `/.well-known/security.txt` com um contato. Quem encontra uma falha e não acha com quem falar desiste ou publica. Responda rápido, agradeça e jamais ameace quem avisou de boa-fé: a próxima pessoa ficará em silêncio.
