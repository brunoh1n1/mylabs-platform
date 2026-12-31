A busca só devolve o que alguém escreveu. Um roteiro ruim, encontrado depressa, continua ruim.

## Para quem se escreve

Imagine a pessoa acordada às 3h, que nunca mexeu nesse serviço. Ela não quer a história do sistema. Quer saber o que olhar e o que fazer.

```markdown
# Pagamentos: conexão com o banco recusada

Serviço: pagamentos · Dono: time-pagamentos · Revisado: 2026-01-10

## Como reconhecer
Alerta ErroAlto em pagamentos, com "conexao recusada" nos registros.

## Impacto
Ninguém consegue pagar. Acione o plantão do banco se passar de 10 min.

## Verificar
1. O banco responde? `pg_isready -h banco`
2. Quantas conexões estão em uso? `make conexoes`

## Resolver
- Conexões no limite: `make reciclar-conexoes`. Efeito em 1 min.
- Banco fora: siga o roteiro "Banco: troca para a réplica".

## Se não resolver
Ligue para a pessoa do segundo nível.
```

Funciona para gente, para a busca e para um agente automático.

## O que faz diferença

- **O texto do erro**, copiado como aparece. É o que vai ser buscado.
- **Comandos completos**, prontos para copiar.
- **O resultado esperado** de cada passo. Sem isso, a pessoa não sabe se deu certo.
- **Quanto tempo esperar.**
- **O risco**, antes do comando, e não depois: "isto derruba as sessões ativas".
- **Quando desistir** e quem chamar.

## Textos vencidos

Um roteiro errado é pior que nenhum. Três hábitos o mantêm vivo:

1. cada um tem dono e **data de revisão**, e a busca mostra a data;
2. corrigir o roteiro faz parte de encerrar o incidente;
3. a cada trimestre, alguém **executa** os mais usados em um ambiente de teste.

Marque os antigos com um aviso automático: "não é revisado há 14 meses".

## Do roteiro ao botão

Os roteiros mostram o que automatizar. Se um passo é sempre igual, ele vira um comando. Se o roteiro inteiro não tem nenhuma decisão, ele pode ser um programa. A escada é:

```text
texto → comando → botão com confirmação → execução automática
```

Suba um degrau por vez, e só depois de o anterior funcionar por um bom tempo.

## A pergunta que fica

No fim de cada plantão, pergunte: "que texto teria me poupado meia hora?". Escreva-o naquele dia, ainda que com dez linhas. Em seis meses, essa coleção vale mais que qualquer ferramenta comprada.
