Quando alguém diz "o servidor está lento", a resposta quase sempre está na lista de processos. Aqui você aprende a lê-la e a agir sem piorar a situação.

## Identidade de um processo

Cada processo tem um número, o **PID**, e o número de quem o iniciou, o **PPID**. Seguindo os pais, você sempre chega ao PID 1, o primeiro processo do sistema.

```bash
ps -ef | head
ps -o pid,ppid,user,etime,cmd -p $$
```

O `$$` é o PID do seu próprio shell. A coluna `etime` mostra há quanto tempo o processo existe, uma informação valiosa: um processo que nasceu há dois minutos em um servidor ligado há meses merece uma pergunta.

## Quem consome o quê

```bash
ps aux --sort=-%cpu | head -5
ps aux --sort=-%mem | head -5
top
```

No `top`, `M` ordena por memória, `P` por processador e `q` sai. Três números no alto da tela resumem a máquina: o **load average** de 1, 5 e 15 minutos.

O load é a quantidade média de processos rodando ou esperando a vez. Compare com o número de núcleos, que o `nproc` mostra. Load 4 em uma máquina de 8 núcleos é tranquilo. Load 4 em uma de 1 núcleo significa fila. E a ordem conta a história: `12, 6, 2` está piorando, `2, 6, 12` está passando.

## Os estados

A coluna `STAT` do `ps` traz uma letra:

| Letra | Significado |
|---|---|
| `R` | rodando ou pronto para rodar |
| `S` | dormindo, à espera de algo. É o normal |
| `D` | preso à espera de disco ou rede |
| `T` | parado |
| `Z` | zumbi: já terminou, mas o pai não leu o resultado |

Muitos processos em `D` indicam problema no disco, não no programa. Zumbis não consomem memória nem processador. Se eles se acumulam, o defeito está no processo **pai**, e não adianta mandar sinal para o zumbi: ele já morreu.

## Sinais

O `kill` tem nome ruim. Ele não mata, ele **envia um sinal**:

```bash
kill 4127         # TERM: encerre, por favor
kill -HUP 4127    # em muitos serviços: releia a configuração
kill -9 4127      # KILL: o sistema corta o processo
```

Com `TERM`, o programa pode fechar arquivos e terminar o que estava gravando. Com `KILL`, ele nem fica sabendo. Um banco de dados cortado no meio de uma escrita precisa se recuperar na próxima partida, e um programa simples pode deixar um arquivo pela metade.

A ordem correta é: envie `TERM`, espere alguns segundos, confira, e só então use `KILL`.

```bash
kill 4127; sleep 5; kill -0 4127 2>/dev/null && echo "ainda vivo"
```

O sinal 0 não faz nada com o processo. Serve apenas para perguntar se ele existe.

## Achar pelo nome

```bash
pgrep -af loja.py
pkill -f loja.py
```

O `-f` compara a linha de comando inteira. Rode sempre o `pgrep` antes do `pkill`, com o mesmo padrão. Um padrão curto demais, como `pkill -f py`, derruba muito mais do que você pretendia.

## Primeiro e segundo plano

O `&` no fim manda o comando para o segundo plano. O `jobs` lista, e o `fg` traz de volta:

```bash
sleep 300 &
jobs
fg %1
```

Se a sua conexão cair, os programas ligados a ela recebem o sinal `HUP` e costumam encerrar. Para uma tarefa longa, há duas saídas: `nohup comando &`, que ignora o sinal, ou o `tmux`, que mantém uma sessão inteira viva e permite voltar a ela depois. Para um serviço permanente, nenhuma das duas é adequada. Esse é o assunto do próximo texto.

## Olhar por dentro

A pasta `/proc` tem um diretório por processo, com informações ao vivo:

```bash
ls -l /proc/4127/cwd          # em que pasta ele trabalha
ls -l /proc/4127/exe          # qual é o executável
tr '\0' ' ' < /proc/4127/cmdline
```

Antes de encerrar um processo desconhecido, gaste trinta segundos aqui. Saber de onde ele veio evita que o problema volte amanhã.
