Todo mundo escreve commits. Poucos escrevem commits que alguém vai agradecer por encontrar. A diferença está em três hábitos.

## 1. Um assunto por commit

Quando um commit mistura uma correção, uma mudança de nome e um ajuste de formatação, a revisão fica cansativa e desfazer vira um quebra-cabeça.

Na vida real, você mexe em várias coisas ao mesmo tempo. O Git permite separar depois, inclusive partes do mesmo arquivo:

```bash
git add -p
```

Ele mostra cada trecho e pergunta se deve entrar. Responda `y` para sim, `n` para não, `s` para dividir em pedaços menores e `q` para sair. É um dos comandos mais valiosos do Git, porque obriga você a **reler o que fez**. Muito `print` esquecido morre aqui.

Antes de confirmar, confira o que vai entrar:

```bash
git diff --staged
```

## 2. Uma mensagem com motivo

O formato mais usado tem três partes:

```text
Limita o upload a 10 MB

Arquivos maiores derrubavam o servidor, que tem 512 MB de memória.
O limite é conferido antes de ler o conteúdo.

Relacionado ao chamado 1432.
```

- **Título** de até uns 50 caracteres, sem ponto final, dizendo o que o commit faz.
- **Uma linha em branco.** Várias ferramentas dependem dela.
- **Corpo** com o motivo e as decisões que não são óbvias no código.

Mudanças triviais não precisam de corpo. Um bom teste: se alguém perguntar "por que isso está assim?" daqui a um ano, a mensagem responde?

## 3. Um padrão combinado

Muitas equipes usam os *Conventional Commits*, que começam com o tipo da mudança:

```text
feat: permite exportar em CSV
fix: evita cobrança dupla ao recarregar
docs: explica como rodar os testes
```

A vantagem é prática: programas leem os prefixos para gerar a lista de novidades e decidir o número da próxima versão. Se a equipe já tem um padrão, siga o dela. Consistência vale mais que preferência.

## O que não fazer

- `git commit -am "wip"` dez vezes e mandar assim para revisão. Trabalhe como quiser no seu branch, mas arrume antes de compartilhar. O módulo 5 mostra como.
- Misturar formatação automática com mudança de comportamento. Mil linhas de espaço escondem a linha que importa. Faça dois commits.
- Deixar código que não funciona no meio do caminho. Se cada commit funciona, a busca pelo commit defeituoso, que você verá no módulo 8, leva minutos.

## Autor e responsável

Cada commit guarda duas pessoas: quem **escreveu** e quem **registrou**. Costumam ser a mesma. São diferentes quando alguém aplica o trabalho de outra pessoa. Para dar crédito a quem fez junto, acrescente no fim da mensagem:

```text
Co-authored-by: Bia Rocha <bia@example.com>
```
