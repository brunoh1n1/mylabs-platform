Uma versão é uma promessa: "este conjunto exato foi testado e está assim". A tag é a forma de registrar essa promessa no Git.

## Criar e enviar

```bash
git tag -a v1.4.0 -m "Frete grátis e prazo na tela"
git push origin v1.4.0
```

O `-a` cria uma tag **anotada**, um objeto próprio com autor, data e mensagem. Sem o `-a`, é só um nome apontando para o commit. Para versões, use sempre a anotada.

O `git push` comum **não envia tags**. É preciso pedir, uma por uma ou com `git push --follow-tags`, que envia as anotadas que ainda não foram.

```bash
git tag -l 'v1.*' --sort=-v:refname
git show v1.4.0
git describe --tags
```

O `describe` dá um nome ao commit atual a partir da tag mais próxima: `v1.4.0-3-g9b03d7e` significa três commits depois da v1.4.0. É ótimo para o programa informar a própria versão.

## Não mova uma tag publicada

Se a `v1.4.0` saiu errada, publique a `v1.4.1`. Mover a tag faz com que duas pessoas tenham conteúdos diferentes com o mesmo nome, e quem já baixou não é avisado. O valor da tag está em não mudar.

## Versionamento semântico

O formato é `MAIOR.MENOR.CORREÇÃO`:

- **CORREÇÃO**: conserta sem mudar como se usa. `1.4.2` vira `1.4.3`.
- **MENOR**: acrescenta algo, e quem já usava continua funcionando. `1.4.2` vira `1.5.0`.
- **MAIOR**: algo que funcionava deixa de funcionar ou muda de comportamento. `1.4.2` vira `2.0.0`.

Os números à direita voltam a zero. Antes da `1.0.0`, tudo pode mudar.

A pergunta que decide é sempre do ponto de vista de **quem usa**: "se eu atualizar sem ler nada, algo quebra?". Tirar um campo da resposta de uma API é mudança MAIOR, mesmo que tenha sido uma linha de código. Reescrever tudo por dentro sem mudar o uso é CORREÇÃO.

## Lista de novidades

O histórico tem a matéria-prima:

```bash
git log --oneline --no-merges v1.4.0..v1.5.0
```

Mas a lista crua de commits não serve para quem usa o programa. Agrupe e traduza:

```text
## 1.5.0 (2026-03-10)

### Novo
- Frete grátis em compras acima de R$ 200.

### Corrigido
- O prazo de entrega aparecia com um dia a menos.
```

Se a equipe usa prefixos como `feat:` e `fix:`, uma ferramenta monta o rascunho e sugere o próximo número.

## Uma tag dispara a publicação

Na maioria das pipelines, enviar uma tag que começa com `v` publica a versão. Isso separa duas decisões: juntar na main, que acontece várias vezes ao dia, e **lançar**, que é um ato deliberado. Restrinja quem pode criar essas tags no servidor, porque elas passam a ser um botão de produção.
