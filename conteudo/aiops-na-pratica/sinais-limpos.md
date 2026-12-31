Um projeto de AIOps que começa pelo modelo costuma terminar em uma demonstração bonita que ninguém usa. O que começa pelos dados melhora o plantão já na primeira semana.

## Os três sinais, vistos por uma máquina

| Sinal | Bom para | Dificuldade para automatizar |
|---|---|---|
| métricas | detectar | cada série tem um normal diferente |
| registros | explicar | texto livre, volume enorme |
| rastros | localizar | nem todos os serviços enviam |
| **mudanças** | dar a causa | quase nunca estão no mesmo lugar |

A última linha é a mais valiosa e a mais esquecida. A maior parte dos incidentes começa com uma mudança: publicação, configuração, certificado, aumento de carga. Registre-as como eventos, com hora, autor e serviço.

## O mínimo de organização

Para cruzar sinais, eles precisam falar a mesma língua:

- **o mesmo nome de serviço** em métricas, registros, rastros e alertas. `pagamentos`, `payments-svc` e `pgto-prod` são o mesmo serviço, e nenhuma máquina adivinha isso;
- **horário em UTC**, com milissegundos;
- **registros estruturados**, em JSON;
- **versão** publicada em cada sinal;
- **dono** de cada serviço, em um catálogo.

Padronizar nomes é trabalho sem glamour. Também é o que mais aumenta a precisão de tudo o que vem depois.

## Reduzir em camadas

**Deduplicar.** O mesmo alerta, disparado de novo a cada minuto, é uma linha com um contador.

**Agrupar.** Alertas do mesmo serviço, em uma janela curta, viram uma notificação. No Alertmanager:

```yaml
route:
  group_by: [servico]
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 4h
```

O `group_wait` espera um pouco antes de avisar, para juntar os que chegam em seguida.

**Inibir.** Se o banco caiu, não avise que doze serviços não falam com ele:

```yaml
inhibit_rules:
  - source_matchers: [alertname = BancoSemConexao]
    target_matchers: [gravidade = aviso]
    equal: [ambiente]
```

**Apagar.** A camada mais eficaz. Um alerta que ninguém tratou nos últimos três meses pode sair. Faça essa lista toda semana.

## Meça o ruído

- alertas por plantão;
- parte deles que exigiu alguma ação;
- parte que era consequência de outro;
- tempo entre o primeiro alerta e a pessoa entender o problema.

Anote os números **antes** de começar. Sem eles, não há como saber se a automação ajudou, e a discussão vira opinião.

## Um aviso

Reduzir ruído pode esconder um problema real. Guarde tudo o que foi agrupado ou silenciado, com o motivo, e revise uma amostra. A pessoa de plantão precisa conseguir abrir o grupo e ver cada alerta que está ali dentro.
