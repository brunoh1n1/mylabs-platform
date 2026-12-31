Comandos se consultam. O que separa quem resolve de quem tenta é o **método**. Este texto resume uma forma de trabalhar que serve para qualquer problema, inclusive os que você nunca viu.

## Antes de tocar em qualquer coisa

**Defina o problema.** "Está lento" não é um problema definido. "A página de busca leva 8 segundos desde as 9h, para todos" é. Quatro perguntas ajudam:

1. O que deveria acontecer, e o que acontece?
2. Desde quando?
3. Para todos ou só para alguns?
4. O que mudou perto desse horário?

A terceira economiza muito tempo. Um problema que atinge só um usuário não está no banco de dados.

## O retrato do primeiro minuto

```bash
uptime                          # carga e tempo ligado
df -h; df -i                    # espaço e inodes
free -h                         # memória
ps aux --sort=-%cpu | head -5   # quem consome
sudo ss -tlnp                   # quem escuta
systemctl --failed              # serviços caídos
journalctl -p err --since "1 hour ago" | tail -30
```

Rode essa lista sempre, mesmo quando já suspeitar da causa. Leva um minuto e evita a visão de túnel, em que você passa uma hora investigando a aplicação com o disco cheio.

No `free -h`, olhe a coluna **available**, não a **free**. O Linux usa a memória ociosa como cache de disco e a devolve quando alguém precisa. Pouca memória "free" é normal.

## Hipóteses que podem ser derrubadas

Uma boa hipótese diz o que você deveria encontrar **se ela for verdadeira**:

> Se o banco está recusando conexões, o log da aplicação terá "connection refused" a partir das 9h.

Agora há um teste rápido. Encontrou, siga por ali. Não encontrou, descarte e vá para a próxima. Procure com o mesmo empenho o que **contraria** a sua ideia. É muito fácil enxergar só o que a confirma.

## Dividir ao meio

Se o caminho tem oito etapas, teste a do meio. Se ali está tudo bem, o defeito está na segunda metade. Três testes localizam a etapa com problema, em vez de oito. O raciocínio vale para uma rede, para um script longo e para uma lista de versões.

## Corrigir

- **Copie antes de editar:** `cp -a app.conf app.conf.2026-02-10`.
- **Uma mudança por vez.** Se você altera três coisas e funciona, não sabe qual resolveu nem quais duas são lixo.
- **Desfaça o que não ajudou.** Tentativas esquecidas viram o próximo incidente.
- **Prefira o reversível.** Mover é melhor que apagar, e parar é melhor que remover.

Com o serviço fora do ar, a prioridade é **restabelecer**, e não entender. Volte para a versão anterior, guarde os registros e investigue com calma depois.

## Conferir de verdade

"O processo está rodando" não prova que o serviço funciona. Teste como o usuário usa: abra a página, faça o pedido, entre no sistema. E volte a olhar depois de alguns minutos, porque alguns defeitos demoram a reaparecer.

## Um registro simples

```text
09:14  alerta: busca lenta para todos
09:16  disco em 100% (/var), log do app com 31 GB
09:20  truncate no log, disco em 22%, busca normal
09:31  logrotate configurado para o app
```

Quatro linhas. Elas contam a história para a equipe, mostram o tempo de cada fase e, daqui a seis meses, resolvem o mesmo problema em cinco minutos.
