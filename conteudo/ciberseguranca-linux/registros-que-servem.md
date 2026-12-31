Registro que ninguém consegue usar durante um incidente é só disco ocupado. O que o torna útil é decidido antes.

## O que registrar

Do ponto de vista da segurança:

- entradas, saídas e tentativas recusadas;
- mudanças de senha, de permissão e de grupo;
- uso de privilégio, como o `sudo`;
- acesso a dados sensíveis: quem viu, e não só quem alterou;
- mudanças de configuração;
- quando o próprio registro foi parado ou apagado.

O que nunca deve entrar: senhas, tokens, números de cartão e o conteúdo completo de pedidos. Um erro clássico é registrar a tentativa de entrada com a senha digitada "para investigar".

## Os lugares no Linux

```bash
journalctl -u ssh --since "2 days ago"     # serviço e período
journalctl _UID=1001                       # o que um usuário gerou
last -a                                    # entradas com sucesso
lastb -a                                   # entradas recusadas, como root
```

O `auth.log`, no Debian, ou o `secure`, no Red Hat, concentram a autenticação. Os nomes variam, e nas versões mais novas podem existir só no journal.

## auditd: ver o que foi feito

Os registros comuns mostram quem entrou, mas não o que a pessoa fez. O `auditd` observa no kernel:

```bash
auditctl -w /etc/passwd -p wa -k contas
auditctl -a always,exit -F arch=b64 -S execve -F euid=0 -F auid>=1000 -F auid!=unset -k root-por-pessoa
ausearch -k contas -i
```

O `auid` é o detalhe precioso: guarda a identidade de quem **entrou**, e ela não muda com o `sudo`. É a resposta para "qual pessoa virou root e rodou isto?".

Comece com poucas regras. Registrar tudo enche o disco e esconde o que importa.

## Fora do alcance

Quem vira root apaga o que quiser na máquina. Por isso, envie os registros para outro lugar **na hora**, com uma conta que só consegue **acrescentar**. Rsyslog, Vector e Fluent Bit fazem isso. A ausência também informa: um servidor que parou de enviar merece um alerta.

## Quanto tempo guardar

Muitas invasões são descobertas semanas ou meses depois. Guardar sete dias significa investigar sem o começo da história. Uma base comum é de 90 dias acessíveis e um ano arquivados. Confira as exigências do seu setor e lembre que registros com dados pessoais também estão sob a LGPD: tenha uma finalidade e um prazo definidos.

## Relógio

Diferenças de poucos minutos entre servidores já embaralham a ordem dos fatos. Use `chrony` ou `systemd-timesyncd`, registre em UTC e confira com `timedatectl`.
