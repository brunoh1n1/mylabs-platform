Instalar programa em servidor não é baixar um arquivo e clicar. Quem controla isso é o **gerenciador de pacotes**, e usá-lo bem poupa horas de investigação.

## O que é um pacote

Um pacote traz os arquivos do programa, a lista de dependências e instruções de instalação. Ele vem de um **repositório** e é assinado digitalmente. O gerenciador confere a assinatura e recusa um pacote adulterado.

## Debian e Ubuntu

```bash
sudo apt update              # atualiza a LISTA de pacotes
apt list --upgradable        # o que tem versão nova
sudo apt upgrade             # instala as versões novas
sudo apt install nginx
sudo apt remove nginx        # remove, mantém a configuração
sudo apt purge nginx         # remove com a configuração
```

O `update` não atualiza nenhum programa. Ele só baixa a lista. Esquecer disso leva ao erro 404 ao instalar: a lista antiga aponta para uma versão que não existe mais.

## Família Red Hat

```bash
sudo dnf check-update
sudo dnf upgrade
sudo dnf install nginx
sudo dnf history             # o que foi feito e quando
sudo dnf history undo 42     # desfaz uma operação
```

O `history undo` é ouro quando uma atualização quebra algo.

## Investigar

| Pergunta | Debian | Red Hat |
|---|---|---|
| De que pacote veio este arquivo? | `dpkg -S /usr/bin/curl` | `rpm -qf /usr/bin/curl` |
| Que arquivos o pacote instalou? | `dpkg -L curl` | `rpm -ql curl` |
| Algum arquivo foi alterado? | `dpkg -V curl` | `rpm -V curl` |

A última linha interessa à segurança. Se um executável do sistema difere do que o pacote entregou, alguém mexeu nele.

## Por que não baixar o instalador do site

O famoso `curl https://... | sudo bash` executa como root um texto que você não leu, sem assinatura. E deixa problemas para depois: o gerenciador não sabe que aquilo existe, não atualiza e não remove. Se não houver alternativa, baixe, leia e só então execute.

Repositórios de terceiros são um meio-termo. Ao adicionar um, você confia nele para instalar **qualquer coisa** como root, para sempre. Adicione poucos.

## Atualizar sem medo

Atualizar pouco e sempre é mais seguro que juntar um ano de mudanças. Um bom ciclo:

1. Aplique em uma máquina de teste.
2. Confira os serviços principais.
3. Aplique em **uma** máquina de produção e observe.
4. Siga para as demais.

Correções de segurança podem entrar sozinhas, com `unattended-upgrades` no Debian e `dnf-automatic` na família Red Hat.

## Atualizou, mas continua vulnerável

Trocar o arquivo no disco não troca o que já está na memória. Um serviço que estava rodando segue com a biblioteca antiga até reiniciar. O `needrestart`, ou o `needs-restarting` na família Red Hat, lista os serviços nessa situação. O kernel exige reiniciar a máquina.
