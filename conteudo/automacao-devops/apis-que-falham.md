Um script que chama uma API funciona no teste e falha em produção pelo mesmo motivo de sempre: ele supõe que a resposta vem, vem logo e vem certa.

## O pedido básico, do jeito certo

```bash
curl -fsS --max-time 10 https://api.exemplo.com/servidores
```

- `-f` transforma 4xx e 5xx em falha do comando.
- `-s` esconde a barra de progresso, e o `-S` mantém os erros visíveis.
- `--max-time` impede que o script espere para sempre. **Sem limite de tempo, um servidor lento trava a sua automação inteira.**

Enviando dados:

```bash
jq -n --arg n web-4 '{nome: $n}' |
  curl -fsS --max-time 10 -X POST -H 'Content-Type: application/json' \
    -H "Authorization: Bearer $TOKEN" -d @- https://api.exemplo.com/servidores
```

O token vem de uma variável, nunca escrito no script. Mesmo assim, em uma máquina compartilhada, ele aparece na lista de processos. Prefira passar o cabeçalho por arquivo, com `-H @cabecalho.txt`.

## O que repetir

| Situação | Repetir? |
|---|---|
| tempo esgotado, conexão recusada | sim |
| 429 | sim, respeitando o `Retry-After` |
| 500, 502, 503, 504 | sim, poucas vezes |
| 400, 404, 422 | não: o pedido está errado e continuará errado |
| 401, 403 | não: repetir pode até bloquear a conta |

## Espera crescente com variação

```bash
tentar() {
  local n=1 max=5
  until "$@"; do
    (( n >= max )) && return 1
    sleep $(( 2 ** (n - 1) )).$(( RANDOM % 10 ))
    n=$((n + 1))
  done
}
tentar curl -fsS --max-time 10 "$URL"
```

As esperas dobram: 1, 2, 4 e 8 segundos. A parte aleatória tem um motivo importante: se mil clientes falham no mesmo instante e todos esperam exatamente 2 segundos, os mil voltam juntos e derrubam o servidor outra vez.

Para casos simples, o próprio `curl` já faz isso:

```bash
curl -fsS --retry 4 --retry-connrefused --max-time 10 "$URL"
```

## Repetir pode duplicar

Você enviou uma cobrança e o tempo esgotou. Ela foi processada? Impossível saber pelo lado de cá. Se o seu script repete, o cliente pode pagar duas vezes.

A solução é a **chave de idempotência**: um identificador único que você cria e envia junto. O servidor guarda e, se receber a mesma chave de novo, devolve o resultado anterior em vez de repetir a operação.

Se a API não oferece isso, consulte antes de repetir: "já existe uma cobrança para o pedido 1432?".

## Páginas

APIs não devolvem dez mil itens de uma vez. O script que lê só a primeira página funciona durante meses, até a empresa crescer e o relatório ficar incompleto em silêncio.

```bash
pagina=1
while :; do
  r=$(curl -fsS --max-time 10 "$URL?pagina=$pagina")
  jq -c '.itens[]' <<<"$r"
  [ "$(jq -r '.proxima // empty' <<<"$r")" ] || break
  pagina=$((pagina + 1))
done
```

Confira no fim se a quantidade recebida bate com o total informado. É uma linha a mais, e ela transforma um erro silencioso em um erro visível.
