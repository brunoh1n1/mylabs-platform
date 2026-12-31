Todo mundo tem backup até precisar dele. A diferença entre ter e achar que tem está em um único passo que quase ninguém faz: **restaurar**.

## tar: juntar e compactar

```bash
tar -czf backup.tar.gz dados/       # criar
tar -tzf backup.tar.gz | head       # listar, sem extrair
tar -xzf backup.tar.gz -C destino/  # extrair em outra pasta
```

As letras são: `c` cria, `t` lista, `x` extrai, `z` usa gzip e `f` indica o arquivo. O `tar` preserva permissões, datas e links, o que uma cópia comum pode perder.

Um cuidado: use caminhos **relativos**. O `-C` antes do nome faz o `tar` entrar na pasta primeiro:

```bash
tar -czf /backup/loja.tar.gz -C /srv loja
```

Assim o conteúdo começa em `loja/`, e você escolhe onde extrair. E sempre liste antes de extrair um arquivo que veio de outra pessoa. Um pacote mal feito espalha arquivos pela pasta atual e sobrescreve os seus.

## rsync: copiar só o que mudou

```bash
rsync -a --delete /srv/loja/ /backup/loja/
```

O `rsync` compara origem e destino e transfere apenas as diferenças. A barra no fim da origem muda o sentido: com ela, copia o **conteúdo** da pasta. Sem ela, cria a pasta dentro do destino.

O `--delete` remove do destino o que não existe mais na origem. Isso deixa a cópia idêntica, e também copia o seu erro: se alguém apagou os dados, a próxima execução apaga do backup. Rode antes com `--dry-run` e lembre que **espelho não é backup**. Backup precisa de versões anteriores.

## Nomes com data

```bash
tar -czf "loja-$(date +%F).tar.gz" -C /srv loja
```

O formato `ano-mês-dia` do `%F` tem uma vantagem prática: em ordem alfabética, os arquivos ficam em ordem de data.

## Conferir a integridade

Um arquivo pode se corromper no transporte ou no disco. A soma de verificação denuncia qualquer mudança:

```bash
sha256sum loja-2026-02-10.tar.gz > loja-2026-02-10.sha256
sha256sum -c loja-2026-02-10.sha256
```

Guarde a soma junto com a cópia. Antes de restaurar, confira.

## Arquivos em uso

Copiar um banco de dados enquanto ele grava produz uma cópia inconsistente: o começo é de um instante, e o fim é de outro. Use a ferramenta do próprio banco, como `pg_dump`, `mysqldump` ou `sqlite3 banco.db ".backup copia.db"`. Elas garantem a foto de um único momento.

## Quanto posso perder?

Duas perguntas definem o seu plano, e quem responde é o negócio:

- **RPO**: quanto dado aceitamos perder? Se a resposta é "uma hora", backup diário não serve.
- **RTO**: em quanto tempo precisamos voltar? Se são 30 minutos, e baixar a cópia leva 4 horas, o plano já falhou.

## A regra 3-2-1

Três cópias, em dois tipos de armazenamento, com uma fora do local. Hoje se acrescenta mais um cuidado: ao menos uma cópia que **não possa ser alterada** pela conta que faz o backup. Ransomware procura e destrói as cópias que consegue alcançar.

## O ensaio

Marque no calendário, uma vez por mês:

1. Pegue a cópia mais recente e uma antiga.
2. Restaure em outra máquina ou pasta.
3. Confira se a aplicação abre e se os dados fazem sentido.
4. Anote quanto tempo levou.

O número do passo 4 é o seu RTO verdadeiro. O outro era um desejo.
