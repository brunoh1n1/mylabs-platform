"Está fora do ar" é um sintoma, não um diagnóstico. Com um método simples, você descobre em poucos minutos em que camada está o problema.

## O mínimo de teoria

Cada máquina tem um **endereço IP**. Em cada máquina, vários programas atendem ao mesmo tempo, e o que os separa é a **porta**. O **DNS** traduz nomes em endereços.

Portas que vale reconhecer: 22 é SSH, 53 é DNS, 80 é HTTP, 443 é HTTPS, 3306 é MySQL e 5432 é PostgreSQL.

O endereço `127.0.0.1`, ou `localhost`, é a própria máquina. Um serviço que escuta só nele **não é acessível de fora**, por mais que o firewall permita. Já `0.0.0.0` significa "em todos os endereços desta máquina".

## Descubra a situação da máquina

```bash
ip -br addr         # endereços
ip route            # por onde o tráfego sai
sudo ss -tlnp       # que programas escutam em que portas
```

Guarde o `ss -tlnp`. Ele responde a duas perguntas de uma vez: o serviço está escutando? Em qual endereço?

```text
State   Local Address:Port   Process
LISTEN  127.0.0.1:5432       postgres
LISTEN  0.0.0.0:443          nginx
```

Aqui o banco só atende a própria máquina, o que é ótimo. O nginx atende todo mundo.

## O roteiro

**1. O nome resolve?**

```bash
getent hosts loja.exemplo.com
dig +short loja.exemplo.com
```

O `getent` usa o mesmo caminho que os programas usam, inclusive o `/etc/hosts`. O `dig` pergunta direto ao DNS. Se os dois discordam, há uma linha esquecida no `/etc/hosts`.

**2. A porta aceita?**

```bash
nc -zv loja.exemplo.com 443
```

**3. O programa responde o que deveria?**

```bash
curl -v https://loja.exemplo.com/saude
```

**4. E na própria máquina?** Entre no servidor e repita com `localhost`. Funciona lá e não funciona de fora? O problema está entre os dois: firewall, balanceador ou endereço de escuta.

## O erro já diz muito

| Mensagem | O que houve | Próximo passo |
|---|---|---|
| `Connection refused` | a máquina respondeu, ninguém escuta na porta | veja se o serviço está no ar |
| `Connection timed out` | ninguém respondeu | firewall, rota, IP errado |
| `Could not resolve host` | o nome não virou endereço | DNS |
| `certificate has expired` | a rede está boa, o certificado venceu | renove |
| `502 Bad Gateway` | o proxy está bem, a aplicação atrás dele não | log da aplicação |

## curl, o canivete

```bash
curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' https://exemplo.com
curl -fsS http://localhost:8080/saude
curl --resolve loja.exemplo.com:443:203.0.113.11 https://loja.exemplo.com
```

O primeiro mostra só o código e o tempo, ótimo para medir. O segundo **falha** quando o servidor responde com erro, o que o torna certo para scripts: sem o `-f`, o `curl` considera sucesso até um erro 500. O terceiro testa um servidor novo antes de mudar o DNS.

## E o ping?

O `ping` testa se a máquina responde a um tipo específico de mensagem, que muitas redes bloqueiam. Não responder ao ping **não prova** que está fora do ar, e responder não prova que o site funciona. Teste a porta do serviço que interessa.
