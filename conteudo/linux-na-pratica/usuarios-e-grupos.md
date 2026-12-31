Permissões só fazem sentido quando se sabe **quem** é cada um. Este texto mostra como o Linux identifica pessoas e serviços e como dividir acesso sem compartilhar senha.

## Usuário é um número

Para o sistema, você não é `ana`: é um número, o UID. O nome é um apelido guardado em `/etc/passwd`:

```bash
id
grep aluno /etc/passwd
```

Cada linha desse arquivo tem sete campos separados por dois-pontos:

```text
aluno:x:1000:1000::/home/aluno:/bin/bash
```

São eles: nome, um `x` que indica que a senha está em outro lugar, UID, GID, descrição, pasta pessoal e o shell inicial. O arquivo é legível por todos, porque programas precisam traduzir números em nomes. Já as senhas embaralhadas ficam em `/etc/shadow`, que só o root lê.

Três faixas ajudam a entender a lista:

| UID | Quem é |
|---|---|
| 0 | root, que ignora as permissões |
| 1 a 999 | contas de serviços, como o servidor web |
| 1000 em diante | pessoas |

O que dá poder é o **número 0**, não a palavra "root". Uma conta chamada `suporte` com UID 0 é root. Guarde isso: é um truque clássico de invasor.

## Contas de serviço

Por que o servidor web tem uma conta só dele? Para limitar o estrago. Se alguém invadir o site, herda as permissões daquela conta, e não as do sistema inteiro. Essas contas costumam ter `/usr/sbin/nologin` como shell, o que impede alguém de abrir uma sessão com elas.

## Grupos resolvem o compartilhamento

Imagine uma pasta usada por Ana e Caio. Abrir para todo mundo é exagero, e trocar senhas é pior. A solução é um grupo:

```bash
sudo groupadd projeto
sudo usermod -aG projeto ana
sudo usermod -aG projeto caio
sudo chgrp projeto /srv/projeto
sudo chmod 770 /srv/projeto
```

Atenção ao `-a` em `usermod -aG`. Sem ele, a pessoa **sai de todos os outros grupos**. É comum alguém perder o acesso ao `sudo` assim. Repare também que a mudança só vale na próxima vez que a pessoa entrar.

## O detalhe que falta: setgid na pasta

Com a pasta acima, um arquivo criado por Ana nasce com o grupo principal dela, e Caio não consegue editá-lo. O *setgid* em uma pasta faz tudo o que for criado ali **herdar o grupo da pasta**:

```bash
sudo chmod 2770 /srv/projeto
ls -ld /srv/projeto
drwxrws--- 2 root projeto 4096 jan 10 09:00 /srv/projeto
```

O `s` no lugar do `x` do grupo mostra que está ativo.

## E o sticky bit

A pasta `/tmp` permite que todos escrevam. Então por que você não consegue apagar o arquivo de outra pessoa ali? Por causa do *sticky bit*, o `t` no fim das permissões:

```bash
ls -ld /tmp
drwxrwxrwt 12 root root 4096 jan 10 09:00 /tmp
```

Com ele, só o dono do arquivo pode removê-lo, mesmo que a pasta seja aberta. Em octal, é o dígito 1 na frente: `chmod 1777`.

## De onde vem a permissão de um arquivo novo

Um arquivo nasce com `666` e uma pasta com `777`, **menos** o que a `umask` retira:

```bash
umask
0022
```

Com `022`, arquivos ficam `644` e pastas `755`. Em um script que grava dados sensíveis, comece com `umask 077`: tudo nasce fechado, e não há aquele instante em que o arquivo existe aberto antes do `chmod`.

## Root com moderação

O `sudo` executa um comando como outro usuário, em geral o root, e **registra quem pediu**. Por isso é melhor que entrar direto como root: você mantém o histórico de quem fez o quê e não corre o risco de esquecer uma sessão poderosa aberta.
