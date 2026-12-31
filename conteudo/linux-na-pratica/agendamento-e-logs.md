Tarefas repetidas precisam de hora marcada, e registros precisam de limite. As duas coisas juntas mantêm um servidor saudável sem ninguém olhando.

## cron

Edite a sua agenda com `crontab -e` e consulte com `crontab -l`. Cada linha tem cinco campos e um comando:

```text
┌ minuto (0-59)
│ ┌ hora (0-23)
│ │ ┌ dia do mês (1-31)
│ │ │ ┌ mês (1-12)
│ │ │ │ ┌ dia da semana (0-7, domingo é 0 ou 7)
30 3 * * * /opt/scripts/backup.sh
```

Alguns modelos:

| Agenda | Quando roda |
|---|---|
| `*/5 * * * *` | a cada 5 minutos |
| `0 8 * * 1-5` | às 8h, de segunda a sexta |
| `0 0 1 * *` | à meia-noite do dia 1 |
| `15 */6 * * *` | aos 15 minutos, a cada 6 horas |

Uma pegadinha: se você preenche o dia do mês **e** o dia da semana, a tarefa roda quando **qualquer um** dos dois bate. `0 0 13 * 5` não é "sexta-feira 13". É todo dia 13 e também toda sexta.

## Funciona na mão e falha no cron

Acontece com todo mundo, quase sempre por um destes motivos:

- **`PATH` mínimo.** O cron não lê o seu `.bashrc`. Use caminhos completos ou defina `PATH=` no topo da agenda.
- **Outra pasta.** O comando começa na pasta pessoal do usuário. Faça `cd` explícito no script.
- **O sinal de porcentagem.** No cron, `%` vira quebra de linha. Escreva `\%` ou coloque o comando em um script.
- **Saída perdida.** Sem e-mail configurado, os erros somem. Registre:

```text
30 3 * * * /opt/scripts/backup.sh >> /var/log/backup.log 2>&1
```

Para testar em condições parecidas, rode com o ambiente vazio:

```bash
env -i HOME="$HOME" PATH=/usr/bin:/bin /opt/scripts/backup.sh
```

## Uma execução por vez

Se a tarefa roda a cada 5 minutos e um dia demora 7, duas cópias rodam juntas e uma atrapalha a outra. O `flock` resolve:

```text
*/5 * * * * flock -n /tmp/sync.lock /opt/scripts/sync.sh
```

O `-n` desiste na hora se a trava já está ocupada.

## Timers do systemd

São a alternativa moderna: registram tudo no journal, evitam execução dupla e recuperam o horário perdido se a máquina estava desligada.

```ini
[Timer]
OnCalendar=*-*-* 03:30:00
Persistent=true
RandomizedDelaySec=10m

[Install]
WantedBy=timers.target
```

O `Persistent=true` executa na próxima partida o que foi perdido. O `RandomizedDelaySec` espalha o horário, para que cem servidores não comecem o backup no mesmo segundo. Veja a agenda com `systemctl list-timers`.

## Rotação de logs

Um log sem rotação cresce até encher o disco. O `logrotate` renomeia, compacta e descarta os antigos:

```text
/var/log/loja/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}
```

- `rotate 14` guarda catorze arquivos. Com `daily`, são duas semanas.
- `delaycompress` deixa o mais recente sem compactar, bom para consultar o dia anterior.
- `missingok` não reclama se o arquivo não existe.
- `copytruncate` copia e esvazia o original. Serve para programas que não reabrem o arquivo, com o risco de perder algumas linhas naquele instante.

Teste sem alterar nada:

```bash
sudo logrotate -d /etc/logrotate.d/loja
```

## Avise quando não rodar

O pior defeito de uma tarefa agendada é o silêncio. O backup pode parar em março, e você só descobre em outubro. Registre a data do último sucesso e crie um alerta para quando ela ficar **velha demais**. Vigiar a ausência de sucesso é mais confiável que esperar uma mensagem de erro.
