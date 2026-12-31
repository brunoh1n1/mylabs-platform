Uma regra de detecção é uma hipótese: "se isto aparecer nos registros, provavelmente há um ataque". Como toda hipótese, precisa ser testada.

## Anatomia

Uma boa regra responde:

- **O que** procura e em qual registro.
- **Por que** isso é suspeito, com a técnica correspondente.
- **O que** pode gerar alarme falso.
- **O que fazer** quando disparar.

O formato aberto **Sigma** escreve isso em YAML e pode ser convertido para várias ferramentas:

```yaml
title: Conta criada com UID 0
logsource: {product: linux, service: auth}
detection:
  selecao:
    - 'useradd*UID=0,*'
  condition: selecao
falsepositives: [nenhum conhecido]
level: critical
tags: [attack.persistence, attack.t1136.001]
```

A etiqueta final aponta para o **MITRE ATT&CK**, um catálogo público de técnicas reais. Ele serve de mapa: para cada técnica relevante para você, existe uma regra? O registro necessário é coletado?

## Tipos de regra

| Tipo | Exemplo | Ponto fraco |
|---|---|---|
| assinatura | texto exato de um programa malicioso | muda uma letra e escapa |
| limite | 10 falhas em 5 minutos | o ataque lento passa |
| sequência | falhas seguidas de sucesso | exige guardar estado |
| novidade | primeira vez que esta conta entra deste país | alarme em viagens |

Combinar dois sinais fracos costuma valer mais que um limite mais apertado. "Dez falhas" gera ruído o dia inteiro. "Dez falhas **e** um sucesso" quase sempre é sério.

## A pirâmide da dor

Quanto incomoda o atacante se você bloquear cada coisa?

- soma de um arquivo: nada, muda um byte;
- endereço IP: quase nada;
- domínio: um pouco;
- ferramenta: bastante;
- **técnica: muito**, porque precisa aprender outro jeito.

Suba a pirâmide sempre que puder.

## O problema da raridade

Imagine uma regra que acerta 99% das vezes, aplicada a um milhão de eventos por dia, dos quais dez são ataques. Ela aponta cerca de dez ataques e **dez mil** alarmes falsos. Mais de 99,9% dos avisos são ruído, com uma regra "99% precisa". Por isso, detecção em grande volume exige regras muito específicas ou a combinação de sinais.

## Teste como código

Guarde as regras no Git. Para cada uma, mantenha dois exemplos: um registro que **deve** disparar e um parecido que **não deve**. Rode na pipeline. Sem o segundo, a regra vai crescendo até disparar com tudo.

E teste ao vivo de vez em quando: execute a técnica em um ambiente de teste, com autorização, e veja se o alerta chega. É comum descobrir que o registro parou de ser enviado há dois meses.
