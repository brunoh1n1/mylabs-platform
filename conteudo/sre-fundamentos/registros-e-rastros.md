As métricas dizem que os erros subiram às 14h07. Para saber **quais** pedidos falharam e **por quê**, você precisa de mais detalhe.

## Registros que uma máquina entende

Compare:

```text
Erro ao processar pedido do cliente
```

```json
{"hora":"2026-02-10T14:07:31Z","nivel":"erro","servico":"pagamentos","rota":"/pagar","pedido":"8f2c","ms":3021,"erro":"tempo esgotado no banco"}
```

O segundo responde perguntas: quantos por minuto, em qual rota, todos com a mesma causa? Um registro estruturado, com um objeto por linha, pode ser filtrado e contado sem expressões regulares frágeis.

```bash
jq -r 'select(.nivel == "erro") | .erro' app.log | sort | uniq -c | sort -rn
```

## O que incluir

- **Quando**, em UTC e com fuso explícito.
- **Onde**: serviço, versão, máquina.
- **O quê**: operação, resultado e duração.
- **Qual**: um identificador que acompanha o pedido por todos os serviços.

O que **não** incluir: senhas, tokens, números de cartão, documentos. Registros são copiados, guardados por meses e lidos por muita gente. Remova o dado sensível na origem, porque depois é tarde.

## Níveis com significado

| Nível | Use quando |
|---|---|
| erro | algo falhou e alguém deveria olhar |
| aviso | estranho, mas o sistema contornou |
| info | eventos normais e relevantes |
| depuração | detalhes, desligados em produção |

Se há milhares de erros por hora e ninguém olha, eles não são erros. Rebaixe ou corrija. Um registro de erro que todos ignoram esconde o próximo que importa.

## Rastros

Um pedido passa por site, API, estoque, banco. Um **rastro** (*trace*) registra o caminho inteiro, e cada etapa é um **trecho** (*span*) com início, duração e quem o chamou:

```text
GET /comprar                          820 ms
├─ validar sessão                      12 ms
├─ consultar estoque                   45 ms
└─ cobrar                             755 ms
   └─ banco: SELECT ... FROM pedidos  730 ms
```

O olhar vai direto ao culpado. Sem o rastro, três equipes provariam, cada uma com o seu gráfico, que o problema é das outras.

O padrão aberto é o **OpenTelemetry**. O identificador do rastro viaja em um cabeçalho HTTP, o `traceparent`, e cada serviço o repassa adiante. Se um deles esquece, o rastro se parte ali.

## Custo

Guardar o rastro de todo pedido é caro. Usa-se **amostragem**: uma pequena parte dos normais e, se a ferramenta permitir, todos os que falharam ou demoraram.

O mesmo vale para os registros. Defina por quanto tempo guardar cada tipo. Trinta dias acessíveis e um ano em armazenamento barato atende a maioria dos casos, mas confira as obrigações legais do seu setor.

## O fio que liga tudo

Coloque o identificador do rastro no registro. Assim, do gráfico você chega ao rastro, e do rastro chega às linhas exatas, em segundos, sem procurar por horário.
