Iniciar um programa com `&` funciona até a primeira reinicialização da máquina. Serviços precisam de alguém que cuide deles, e na maioria das distribuições esse alguém é o **systemd**.

> O ambiente dos laboratórios é um contêiner e não roda o systemd. Você vai escrever o arquivo aqui e pode aplicá-lo em uma máquina virtual sua.

## O arquivo de unidade

Cada serviço é descrito em um arquivo `.service`, em `/etc/systemd/system/`:

```ini
[Unit]
Description=Loja virtual
After=network-online.target
Wants=network-online.target

[Service]
User=loja
WorkingDirectory=/srv/loja
ExecStart=/usr/bin/python3 /srv/loja/loja.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Vale entender cada escolha:

- **`User=`** define com que conta o serviço roda. Sem essa linha, ele roda como root, e uma falha no programa entrega a máquina inteira.
- **`ExecStart=`** exige caminho completo. O systemd não usa o seu `PATH`.
- **`Restart=on-failure`** reinicia quando o programa termina com erro. O `RestartSec` evita uma repetição frenética.
- **`WantedBy=`** diz em que momento da partida da máquina o serviço entra.
- **`After=`** trata só da ordem. Quem cria a dependência é o `Wants=` ou o `Requires=`.

## O dia a dia

```bash
sudo systemctl daemon-reload       # leia os arquivos de novo
sudo systemctl enable --now loja   # inicie agora e em toda partida
systemctl status loja
sudo systemctl restart loja
```

Dois enganos muito comuns:

1. Editar o arquivo e esquecer o `daemon-reload`. O systemd continua usando a versão antiga.
2. Achar que `start` basta. Ele inicia agora, mas quem garante a volta após reiniciar a máquina é o `enable`.

## Registros

Tudo o que o programa escreve na saída vai para o *journal*:

```bash
journalctl -u loja -n 50          # as últimas 50 linhas
journalctl -u loja -f             # acompanhar
journalctl -u loja --since "1 hour ago" -p err
```

A opção `-p err` mostra só erros e o que for mais grave. Por isso um serviço moderno não precisa administrar o próprio arquivo de log: basta escrever na saída padrão.

## Lendo o status

```text
● loja.service - Loja virtual
     Loaded: loaded (/etc/systemd/system/loja.service; enabled)
     Active: failed (Result: exit-code) since Mon 09:12:03
    Process: 4127 ExecStart=/usr/bin/python3 (code=exited, status=203/EXEC)
```

O código no fim é uma pista direta:

| Código | O que costuma ser |
|---|---|
| `203/EXEC` | o caminho do `ExecStart` está errado ou não é executável |
| `217/USER` | o usuário de `User=` não existe |
| `200/CHDIR` | a pasta de `WorkingDirectory=` não existe |
| `status=1` | o programa iniciou e falhou. Leia o journal |

## Segurança quase de graça

Algumas linhas reduzem muito o que o serviço alcança se for invadido:

```ini
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
ReadWritePaths=/srv/loja/dados
```

Com elas, o sistema inteiro fica somente leitura para o serviço, exceto a pasta indicada. As pastas pessoais somem, e o `/tmp` passa a ser só dele. Aplique uma por vez e teste, porque cada programa tem necessidades próprias. O comando `systemd-analyze security loja` dá uma nota e lista o que ainda dá para restringir.
