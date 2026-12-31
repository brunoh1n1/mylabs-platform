Sistemas modernos consertam sozinhos boa parte das falhas: contêineres são recriados, servidores doentes saem do balanceador, réplicas assumem o banco. Todos usam o mesmo laço, e entendê-lo ajuda a configurar qualquer um deles.

## O laço de controle

```text
repita para sempre:
    observado = medir()
    se observado ≠ desejado:
        agir()
    esperar um pouco
```

O valor está em repetir. Uma ação que falhou será tentada de novo na próxima volta, sem um tratamento especial. Por isso, cada ação precisa ser **idempotente**.

## Medir direito

| Verificação | Pega | Não pega |
|---|---|---|
| o processo existe? | morte | travamento |
| a porta aceita conexão? | morte | travamento da aplicação |
| `/saude` responde a tempo? | morte e travamento | resposta errada |
| uma operação real funciona? | quase tudo | é cara e pode ter efeito colateral |

A terceira é o ponto de equilíbrio. Mantenha o `/saude` simples e rápido, e sem consultar dependências externas, para que a queda do banco não reinicie todo mundo.

## Não aja no primeiro sinal

Uma falha isolada pode ser um soluço da rede. Exija duas ou três seguidas antes de agir. E, depois de agir, dê tempo: um serviço que leva 40 segundos para iniciar será reiniciado para sempre por um guardião que confere a cada 10.

## Espera crescente

O Kubernetes, ao ver um contêiner morrer repetidamente, espera 10 segundos, depois 20, 40, até 5 minutos. É o famoso `CrashLoopBackOff`. O nome não é o defeito: significa "ele morre logo ao iniciar, e estou esperando antes de tentar de novo". A causa está no registro da execução **anterior**:

```bash
kubectl logs --previous nome-do-pod
```

## O que o systemd já faz

Antes de escrever o seu, veja se um pronto resolve:

```ini
[Unit]
StartLimitIntervalSec=300
StartLimitBurst=3

[Service]
Restart=on-failure
RestartSec=5
```

Reinicia em caso de falha, espera 5 segundos e desiste após 3 vezes em 5 minutos. Ele cobre a **morte** do processo. Para o travamento, há o `WatchdogSec`, em que o próprio serviço precisa dar sinal de vida.

## Quando a cura faz mal

- Um defeito de medição marca **todos** os servidores como doentes, e o sistema remove todos. Boas ferramentas param se a proporção for grande demais.
- O reinício diário esconde um vazamento por anos.
- Dois sistemas de correção brigam: um aumenta, o outro diminui.

Por isso, cada ação automática gera um registro, e alguém olha o total toda semana. Autocura compra tempo. Não substitui o conserto.
