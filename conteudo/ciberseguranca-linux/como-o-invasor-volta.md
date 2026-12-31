Depois de entrar, a prioridade de um invasor é garantir a volta, porque a porta original pode ser fechada. Conhecer os esconderijos é o que permite fazer a limpeza direito.

## Chaves de SSH

```bash
find / -name 'authorized_keys*' -not -path '/proc/*' -exec ls -l {} + 2>/dev/null
```

Uma chave a mais dá acesso sem senha e sobrevive à troca dela. Confira o de **todas** as contas, inclusive as de serviço, e também a opção `AuthorizedKeysFile` no `sshd_config`, que pode apontar para outro lugar.

## Tarefas agendadas

```bash
ls -la /etc/cron* /var/spool/cron/crontabs/
systemctl list-timers --all
atq
```

São muitos lugares: `/etc/crontab`, `/etc/cron.d`, as pastas diárias e a lista de cada usuário. Desconfie de comandos com `base64 -d`, `curl ... | sh` ou caminhos em `/tmp` e `/dev/shm`.

## Serviços

```bash
systemctl list-unit-files --state=enabled
find /etc/systemd /usr/lib/systemd -newermt '2026-01-10' -name '*.service'
```

O nome imita algo legítimo: `systemd-networkd-helper.service`, `dbus-daemon2.service`. O conteúdo entrega: um `ExecStart` em uma pasta incomum.

## Arquivos de perfil

O `.bashrc`, o `.profile` e o `/etc/profile.d` rodam quando alguém entra. Uma linha ali pode capturar senhas, com um `sudo` falso:

```bash
alias sudo='/home/ana/.cache/.s'
```

## Contas e privilégios

```bash
awk -F: '$3 == 0' /etc/passwd        # só o root deveria aparecer
find / -xdev -perm -4000 -type f     # setuid inesperado
grep -r NOPASSWD /etc/sudoers.d
```

## Mais fundo

- **Bibliotecas:** `/etc/ld.so.preload` carrega um código em todo programa. Em um sistema normal, o arquivo nem existe.
- **PAM:** um módulo alterado aceita uma senha mestra.
- **Página web:** um arquivo `.php` no meio dos envios de imagens executa comandos pelo navegador.
- **Kernel:** um módulo pode esconder processos e arquivos. Nesse nível, a máquina não é mais confiável para investigar a si mesma.

## O truque do tempo

Procure o que mudou perto da invasão:

```bash
find /etc /usr/local /home -newermt '2026-01-12 03:00' ! -newermt '2026-01-12 06:00' -type f
```

A data de modificação (`mtime`) pode ser falsificada com `touch -d`. A de mudança do registro do arquivo (`ctime`) é bem mais difícil de forjar. Quando as duas divergem muito, desconfie:

```bash
find /usr/bin -type f -newerct '2026-01-12' ! -newermt '2026-01-12'
```

## Na nuvem também

O retorno pode nem estar no servidor: uma chave de acesso nova, uma conta de serviço, uma regra de encaminhamento no e-mail, um aplicativo autorizado. Se a identidade foi comprometida, a busca precisa incluir tudo o que aquela identidade alcança.
