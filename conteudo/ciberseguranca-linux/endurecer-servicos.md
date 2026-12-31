Endurecer (*hardening*) é tirar de um sistema tudo o que ele não precisa para funcionar. O ganho vem de limitar o que um serviço pode fazer **depois** de invadido.

## Isolar com o systemd

O systemd consegue restringir um serviço sem mudar uma linha do programa:

```ini
[Service]
User=loja
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
ReadWritePaths=/var/lib/loja
CapabilityBoundingSet=
RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX
MemoryMax=512M
```

Lendo: roda como `loja`, nunca ganha privilégio, enxerga o sistema como somente leitura, não vê as pastas pessoais, tem um `/tmp` só dele e só grava em um lugar.

Veja a nota de cada serviço, com sugestões:

```bash
systemd-analyze security loja.service
```

Acrescente uma opção por vez e teste. Ligar todas de uma vez e ver o serviço parar não ensina qual delas era incompatível.

## Rede

A regra de um bom firewall: **negar tudo e liberar o necessário**.

```text
tcp dport { 80, 443 } accept
tcp dport 22 ip saddr 203.0.113.0/24 accept
ct state established,related accept
drop
```

E não esqueça da **saída**. Um servidor de banco precisa iniciar conexões com a internet? Bloquear a saída impede que um invasor baixe ferramentas e envie os dados para fora.

## Atualizações

A maior parte das invasões por falha conhecida acontece **depois** de a correção existir. Automatize as de segurança:

```bash
sudo apt install unattended-upgrades
```

Combine com uma janela de reinício. Uma biblioteca atualizada só vale para os programas iniciados depois. O comando `needrestart` mostra quais ainda usam a versão antiga.

## Vigiar a integridade

```bash
# fotografia
find /etc /usr/local/bin -xdev -type f -print0 | sort -z | xargs -0 sha256sum > base.sha256

# comparação, dias depois
sha256sum -c --quiet base.sha256
```

A comparação mostra arquivos **alterados** e **removidos**. Os **novos** não aparecem: para eles, compare as listas de nomes. Guarde a fotografia fora da máquina, porque quem pode alterar o programa também pode alterar a lista.

Ferramentas como AIDE e Wazuh fazem isso com mais recursos.

## Mandatório por cima do comum

O AppArmor e o SELinux acrescentam uma segunda camada: mesmo o root de um serviço só faz o que o perfil permite. Quando algo não funciona, a tentação é desligá-los. Resista: veja o que foi negado, com `journalctl -k | grep -i denied`, e ajuste o perfil.

## Siga uma referência

Não invente a sua lista. Os guias do CIS, gratuitos, trazem recomendações por sistema, com o motivo de cada uma. Escolha as que fazem sentido, automatize e registre as que decidiu não seguir.
