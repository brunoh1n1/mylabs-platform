Entre o `docker run` do seu computador e a produção há uma série de decisões. Nenhuma é difícil, mas cada uma esquecida vira um incidente.

## Limites

Sem limites, um contêiner com vazamento de memória consome a máquina inteira e leva os vizinhos junto:

```bash
docker run --memory 512m --cpus 1 --pids-limit 200 loja:1.4
```

Quando passa do limite de memória, o kernel encerra o processo. O sinal é o código de saída **137** e a indicação `OOMKilled` no `docker inspect`. Se aparecer, há duas possibilidades: o limite está baixo demais ou há um vazamento. Olhe o gráfico de memória ao longo do tempo. Uma rampa que sobe sem parar é vazamento.

## Está vivo? Está pronto?

São perguntas diferentes:

- **Vivo** (*liveness*): o processo travou? Se sim, reinicie.
- **Pronto** (*readiness*): pode receber usuários agora? Se não, pare de enviar tráfego, mas não reinicie.

Um serviço que ainda está carregando dados está vivo e não está pronto. Confundir os dois cria um laço de reinícios: o sistema mata o serviço porque ele demora a iniciar, e ele nunca termina de iniciar.

Outro erro clássico é incluir o banco de dados na verificação de vida. O banco cai por um minuto, **todas** as cópias da aplicação são consideradas mortas e reiniciam juntas. O problema de um vira o problema de todos.

## Registros

Escreva na saída padrão, uma linha por evento, de preferência em JSON:

```json
{"hora":"2026-02-10T09:14:03Z","nivel":"erro","rota":"/pagar","ms":3021,"pedido":"8f2c"}
```

Quem coleta e guarda é a plataforma. Limite o tamanho, porque o Docker, por padrão, não limita:

```json
{"log-driver": "local", "log-opts": {"max-size": "10m", "max-file": "3"}}
```

## Dados

Tudo o que é gravado dentro do contêiner desaparece com ele. O que precisa ficar vai para um volume:

```bash
docker run -v dados-loja:/dados loja:1.4
```

E volume não é backup. Ele protege da troca do contêiner, não de um disco com defeito nem de um `DELETE` sem `WHERE`.

## Encerrar com elegância

Ao receber `TERM`, a aplicação deve parar de aceitar pedidos novos, terminar os que estão em andamento, fechar as conexões e sair. Sem isso, cada publicação derruba alguns usuários no meio do que faziam.

Teste: envie um pedido demorado e rode `docker stop`. A resposta chegou?

## Qual versão está no ar?

Não use `latest` em produção. Com ela, ninguém sabe o que está rodando, e "voltar para a anterior" não significa nada. Marque a imagem com a versão ou com o commit:

```bash
docker build -t loja:1.4.0 -t loja:$(git rev-parse --short HEAD) .
```

Para garantia total, use o *digest*, `loja@sha256:...`, que identifica o conteúdo exato e não pode ser trocado.
