Quem defende precisa conhecer os caminhos que um invasor procura depois de entrar com uma conta comum. Quase todos são erros de configuração, e não falhas sofisticadas.

## 1. Arquivos graváveis executados pelo root

```bash
# arquivos que qualquer um pode alterar
find / -xdev -type f -perm -0002 2>/dev/null

# pastas graváveis por todos, sem a proteção do sticky bit
find / -xdev -type d -perm -0002 ! -perm -1000 2>/dev/null
```

Cruze com o que o root executa: tarefas em `/etc/cron*`, unidades em `/etc/systemd/system`, scripts de backup.

A permissão da **pasta** importa tanto quanto a do arquivo. Para apagar ou trocar um arquivo, basta poder escrever na pasta. O *sticky bit*, o `t` no `/tmp`, restringe isso ao dono de cada arquivo.

## 2. Caminhos relativos

Um script do root contém:

```bash
cd /srv/app
tar -czf backup.tar.gz *
```

Dois problemas. Se o `PATH` inclui uma pasta gravável, um `tar` falso é executado no lugar. E o `*` se expande para os nomes dos arquivos: um arquivo chamado `--checkpoint-action=exec=...` vira uma **opção** do `tar`. Corrija com caminhos completos e `./*` ou `--`.

## 3. setuid e capabilities

```bash
find / -xdev -perm /6000 -type f 2>/dev/null
getcap -r / 2>/dev/null
```

As *capabilities* dividem o poder do root em partes. São melhores que o setuid quando bem usadas: `cap_net_bind_service` permite só abrir portas abaixo de 1024. Mas `cap_setuid` em um interpretador é root completo. Pouca gente lembra de verificar o segundo comando.

## 4. sudo generoso

```bash
sudo -l
```

Procure `NOPASSWD`, `ALL` e programas que executam outros. O site GTFOBins lista dezenas deles. Consulte-o como defesa: antes de liberar um programa no `sudo`, veja se ele está lá.

## 5. Grupos que valem root

| Grupo | Por quê |
|---|---|
| `docker` | monta o disco inteiro em um contêiner |
| `lxd` | o mesmo |
| `disk` | lê e grava o disco direto |
| `shadow` | lê os hashes das senhas |

Colocar alguém no grupo `docker` "só para rodar contêineres" é dar root sem perceber.

## 6. Segredos deixados pelo caminho

Senhas em scripts, no histórico do shell, em `.env` legível, na linha de comando de um processo. Todos os usuários podem ver os argumentos dos processos com `ps aux`. Passe segredos por arquivo restrito, e não por argumento.

## A ordem da defesa

1. Mantenha o sistema atualizado.
2. Remova o que não é usado.
3. Confira dono e permissão de tudo que o root executa.
4. Repita a verificação toda semana, com um script que avisa **o que mudou**.
