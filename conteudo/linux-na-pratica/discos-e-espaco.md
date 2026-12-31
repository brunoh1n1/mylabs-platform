Poucos incidentes são tão comuns quanto "disco cheio", e poucos têm sintomas tão variados. O site para de aceitar envios, o banco recusa gravações, ninguém consegue entrar. Tudo pela mesma causa.

## Como o Linux enxerga discos

Não existem letras como `C:`. Cada disco é **montado** em uma pasta da árvore. Um servidor pode ter o sistema em `/`, os dados em `/srv` e os registros em `/var`, cada um em um disco diferente, e você navega entre eles sem perceber.

```bash
df -h
lsblk
findmnt /var
```

O `df` mostra os sistemas de arquivos montados e o espaço de cada um. O `lsblk` mostra os discos físicos e as partições. O arquivo `/etc/fstab` define o que é montado quando a máquina liga. Um erro nele pode impedir a partida, por isso teste com `mount -a` antes de reiniciar.

## Roteiro para disco cheio

**1. Qual disco?**

```bash
df -h
```

**2. Qual pasta?** Desça um nível por vez, sempre pela mais pesada:

```bash
sudo du -xh --max-depth=1 /var | sort -h | tail
```

O `-x` impede que o `du` entre em outros discos montados ali dentro, o que confundiria a conta.

**3. Qual arquivo?**

```bash
sudo find /var/log -xdev -type f -size +100M -exec ls -lh {} +
```

**4. Posso apagar?** Antes de remover, pergunte o que é e quem usa. Log antigo, em geral, pode ser compactado. Arquivo de banco de dados, nunca apague por conta própria.

## O disco cheio que não aparece

Existem dois casos que enganam até gente experiente.

**O arquivo apagado que ainda ocupa espaço.** Quando você remove um arquivo aberto por um programa, o nome some, mas o conteúdo continua no disco até o programa fechá-lo. O `df` diz cheio, o `du` não encontra nada. Para achar o culpado:

```bash
sudo lsof +L1
```

Reiniciar o serviço resolve. E o jeito certo de esvaziar um log em uso é zerar o conteúdo, sem apagar o nome:

```bash
sudo truncate -s 0 /var/log/app/app.log
```

**Os inodes acabaram.** Cada arquivo ocupa um registro chamado *inode*, e a quantidade deles é limitada. Milhões de arquivos minúsculos esgotam os inodes com o disco ainda pela metade. O erro é o mesmo, "No space left on device":

```bash
df -i
```

Sessões de sites e filas de e-mail são as causas mais frequentes.

## Links: dois nomes, um conteúdo

Um **link físico** é outro nome para o mesmo conteúdo. Os dois nomes valem igual, e o conteúdo só some quando o último for removido.

Um **link simbólico** é um arquivinho que guarda um caminho. Se o destino some, o link fica quebrado.

```bash
ln dados.txt copia.txt          # link físico
ln -s /srv/app/2.4 /srv/app/atual   # link simbólico
```

O uso mais elegante do link simbólico é a publicação de versões. O servidor sempre lê `atual`. Para publicar, você troca o destino. Para voltar atrás, aponta de novo para a versão anterior:

```bash
ln -sfn /srv/app/2.5 /srv/app/atual
```

O `-n` importa: sem ele, como `atual` já aponta para uma pasta, o novo link seria criado **dentro** dela.

## Prevenir

- Alerta em 80% de uso, não em 99%. Você quer tempo para agir com calma.
- Rotação de logs configurada para tudo que grava registro.
- `/var` separado de `/`, para que um log descontrolado não derrube o sistema.
