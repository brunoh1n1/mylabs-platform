O SSH abre um terminal em outra máquina por um canal cifrado. É a ferramenta de todo dia de quem administra servidores e também uma das portas mais atacadas da internet. Vale configurar direito.

## Crie a sua chave

```bash
ssh-keygen -t ed25519 -C "notebook do trabalho"
```

São criados dois arquivos em `~/.ssh`:

- `id_ed25519` é a **privada**. Nunca sai da sua máquina, nunca vai por mensagem, nunca entra em um repositório.
- `id_ed25519.pub` é a **pública**. Pode ser distribuída sem medo.

Defina uma frase de proteção quando ele pedir. Se levarem o seu computador, a chave sozinha não servirá para nada. O `ssh-agent` guarda a frase durante a sessão, e você não precisa digitá-la a cada acesso.

## Autorize no servidor

```bash
ssh-copy-id ana@203.0.113.10
```

O comando acrescenta a sua chave pública ao arquivo `~/.ssh/authorized_keys` do servidor. Cada linha desse arquivo é uma pessoa ou máquina autorizada. Para retirar o acesso de alguém, remova a linha.

## Permissões que o SSH exige

O SSH se recusa a usar arquivos que outras pessoas podem ler:

```bash
chmod 700 ~/.ssh
chmod 600 ~/.ssh/id_ed25519 ~/.ssh/authorized_keys ~/.ssh/config
```

Se a chave está certa e mesmo assim o servidor pede senha, a causa mais provável é permissão aberta demais, na sua máquina ou na de destino. O `ssh -v` mostra cada tentativa.

## Um arquivo que poupa memória

Em vez de decorar endereços, descreva cada máquina em `~/.ssh/config`:

```text
Host loja
    HostName 203.0.113.10
    User ana
    IdentityFile ~/.ssh/id_ed25519

Host banco
    HostName 10.0.0.9
    User ana
    ProxyJump loja
```

Agora `ssh loja` basta. O segundo bloco mostra algo muito útil: o banco está em uma rede interna, e o `ProxyJump` passa pela máquina `loja` para alcançá-lo. Só ela precisa estar exposta. O `scp` e o `rsync` usam o mesmo arquivo.

## A pergunta do primeiro acesso

```text
The authenticity of host '203.0.113.10' can't be established.
ED25519 key fingerprint is SHA256:...
```

O SSH está avisando que não conhece aquela máquina. O correto é conferir a impressão digital com quem a administra. Depois do "yes", ela fica guardada em `known_hosts`.

Se um dia aparecer **REMOTE HOST IDENTIFICATION HAS CHANGED**, pare. Pode ser só um servidor recriado, mas também é o que você veria se alguém estivesse no meio da conexão. Descubra o motivo antes de apagar a linha antiga.

## Endurecendo o servidor

Em `/etc/ssh/sshd_config`:

```text
PermitRootLogin no
PasswordAuthentication no
AllowGroups acesso-ssh
```

Sem senha, os ataques de adivinhação deixam de funcionar. Siga esta ordem para não se trancar para fora:

1. Confirme que você entra com a chave.
2. Altere o arquivo e valide com `sudo sshd -t`.
3. Recarregue o serviço **sem fechar** a sessão atual.
4. Abra uma segunda sessão, em outra janela, para testar.
5. Só então feche a primeira.
