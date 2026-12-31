No Linux, tudo parte de uma única raiz: `/`. Não existe `C:` nem `D:`. Um disco novo aparece como mais uma pasta dentro dessa árvore.

## Dois jeitos de dizer onde algo está

- **Caminho absoluto** começa com `/` e vale de qualquer lugar: `/var/log/nginx/error.log`.
- **Caminho relativo** parte da pasta em que você está: `logs/hoje.txt`.

Três atalhos aparecem o tempo todo:

| Atalho | Significa |
|---|---|
| `.` | a pasta atual |
| `..` | a pasta acima |
| `~` | a sua pasta pessoal |

## Os comandos do dia a dia

```bash
pwd                       # onde estou?
ls -la                    # o que há aqui, inclusive arquivos ocultos
cd /var/log               # ir para uma pasta
mkdir -p projeto/src/api  # criar pastas, inclusive as intermediárias
cp origem destino         # copiar (com -r para pastas)
mv origem destino         # mover ou renomear
rm arquivo                # apagar, sem lixeira
```

Mover e renomear são a mesma operação. `mv app.conf app.conf.antigo` apenas troca o nome.

## Curingas economizam trabalho

O shell troca `*` pelos nomes que combinam **antes** de rodar o comando:

```bash
mv *.log arquivados/
```

Se houver 300 arquivos `.log`, o `mv` recebe os 300 nomes. Antes de um `rm` com curinga, rode o mesmo padrão com `ls`: você vê exatamente o que seria apagado.

## Cuidado com espaços

O shell separa argumentos por espaço. Um arquivo chamado `relatorio final.txt` precisa de aspas:

```bash
mv "relatorio final.txt" relatorio-final.txt
```

No próximo lab, você usa isso para arrumar a pasta de um servidor.
