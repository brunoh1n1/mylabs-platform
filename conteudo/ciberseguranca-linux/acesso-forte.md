A senha é a proteção mais usada e a mais fraca. Este texto mostra como reduzir a dependência dela.

## Regras que funcionam

As recomendações mudaram. Hoje, o NIST, referência na área, orienta:

- **Comprimento** acima de complexidade: ao menos 15 caracteres se for a única proteção.
- **Não** exigir troca periódica. Ela produz `Verao2025!`, `Outono2025!`. Troque quando houver suspeita.
- **Não** exigir combinações de símbolos.
- **Recusar** senhas que já apareceram em vazamentos.
- **Permitir colar**, para que o gerenciador funcione.

## Segunda etapa

Nem todas são iguais:

| Tipo | Resiste a páginas falsas? |
|---|---|
| código por SMS | não, e o número pode ser clonado |
| aplicativo com código de 6 dígitos | não, a pessoa digita na página falsa |
| aviso no celular para aprovar | pouco, a pessoa aprova por cansaço |
| chave física ou *passkey* | **sim** |

Qualquer uma é muito melhor que nenhuma. Mas a última linha é diferente: a chave confere o endereço do site e se recusa a responder ao falso, mesmo que a pessoa seja enganada.

## SSH do jeito certo

```bash
ssh-keygen -t ed25519 -C "notebook da ana"
ssh-copy-id ana@servidor
```

A chave privada fica no seu computador, com uma frase secreta. A pública vai para o servidor. Depois de testar, em outra janela, desligue as senhas em `/etc/ssh/sshd_config`:

```text
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
AllowGroups acesso-ssh
MaxAuthTries 3
```

Confira **antes** de recarregar, e mantenha a sessão atual aberta até conseguir entrar por outra:

```bash
sudo sshd -t && sudo systemctl reload ssh
```

Atenção à ordem: no `sshd_config`, vale a **primeira** ocorrência de cada opção. E arquivos em `sshd_config.d` costumam ser lidos antes. Veja o resultado final com `sudo sshd -T`.

## Contas de pessoas e de programas

- Uma conta por pessoa. Com conta compartilhada, o registro diz "admin fez", e admin é todo mundo.
- Contas de serviço sem shell: `/usr/sbin/nologin`.
- Saiu da empresa? O acesso termina **no mesmo dia**, de uma lista única.

## sudo, com limite

```text
%suporte ALL=(root) /usr/bin/systemctl restart loja.service
```

O grupo só reinicia aquele serviço. Cuidado com programas que abrem outros: permitir `vim`, `less` ou `find` como root equivale a dar root completo, porque todos conseguem iniciar um shell.

Edite sempre com `visudo`, que confere a sintaxe. Um erro nesse arquivo pode bloquear o `sudo` de todos.
