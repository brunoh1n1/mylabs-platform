A pergunta "o que mudou?" resolve mais incidentes que qualquer painel. Automatizar a resposta é um dos projetos de AIOps mais simples e mais úteis.

## Um registro único de mudanças

Junte em um só lugar tudo o que altera o sistema:

```json
{"quando": "2026-01-15T14:02:00Z", "servico": "banco", "tipo": "configuracao",
 "autor": "pipeline", "descricao": "reduz o máximo de conexões", "link": "..."}
```

Inclua o que se costuma esquecer: configuração, certificado, chaves de funcionalidade, migração de dados, tarefas agendadas, escala automática e mudanças do **provedor**. Um passo na pipeline e um formulário curto para o que é manual resolvem quase tudo.

## Pontuar suspeitas

Nem toda mudança recente tem o mesmo peso. Um esquema que funciona bem:

| Sinal | Peso |
|---|---|
| mudou o serviço raiz | alto |
| mudou algo de que os afetados dependem | médio |
| mudou um serviço sem relação | descarte |
| foi minutos antes | aumenta |
| foi **depois** do primeiro alerta | descarte |

O último evita um erro comum: apontar a **correção** como a causa.

Use pesos simples e visíveis. Quem está de plantão precisa entender por que a lista está naquela ordem.

## A janela

Trinta minutos pegam a maioria das falhas imediatas. Outras demoram: um vazamento de memória leva horas, e um certificado vencido foi "mudado" há um ano. Mostre primeiro a janela curta e deixe à mão a de 24 horas.

## Coincidência é comum

Uma empresa com 200 publicações por dia tem, em média, 4 em qualquer janela de 30 minutos. **Sempre** haverá uma mudança recente para culpar. Por isso o filtro pelo mapa importa: ele reduz de quatro candidatas para uma ou nenhuma.

E admita "nenhuma mudança encontrada". Essa também é uma resposta útil: aponta para capacidade, dependência externa ou algo que ninguém registrou.

## Confirmar

A correlação propõe. Três formas de confirmar, da mais rápida à mais lenta:

1. **desfazer** a mudança e observar;
2. comparar quem recebeu e quem não recebeu: só a versão nova falha?
3. reproduzir em outro ambiente.

Em um incidente, a primeira costuma ser a certa, mesmo sem certeza. Desfazer uma mudança inocente custa minutos.

## Feche o ciclo

Depois de cada incidente, anote se a mudança apontada em primeiro lugar era mesmo a causa. Com vinte registros, você sabe quanto confiar na ferramenta e quais pesos ajustar. É o começo do conjunto de avaliação do módulo 9.
