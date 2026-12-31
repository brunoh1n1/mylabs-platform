Um incidente é uma situação que exige resposta coordenada. O sistema não precisa estar fora do ar: basta que o impacto, ou o risco, seja maior que o de um dia comum.

## Níveis

| Nível | Situação | Resposta |
|---|---|---|
| 1 | serviço principal parado para muita gente | todos os papéis, agora, a qualquer hora |
| 2 | parte importante prejudicada, ou há contorno | equipe responsável, agora |
| 3 | impacto pequeno | horário comercial |

Escolha o nível em um minuto. Se errar, mude depois. Discutir se é 1 ou 2 enquanto os clientes esperam é tempo jogado fora.

## A primeira meia hora

1. **Confirme** o sintoma com os seus próprios olhos.
2. **Declare** e abra um canal só para isso.
3. **Nomeie** quem coordena: "Eu coordeno. Ana investiga o banco. Caio comunica."
4. **Reduza o impacto.** Voltar a versão, desligar a funcionalidade, desviar o tráfego.
5. **Atualize** a cada 15 ou 30 minutos.

Note a ordem do passo 4: reduzir vem antes de entender. Se houve uma publicação há dez minutos, volte-a. Se era outra coisa, você perdeu dois minutos.

## Quem coordena

Mantém a visão do todo. Pergunta "o que já sabemos?", "quem está vendo isso?", "qual é o próximo passo e quando teremos resposta?". Não abre o terminal. No momento em que mergulha em um log, ninguém mais está coordenando.

Também cuida das pessoas. Depois de algumas horas, a qualidade das decisões despenca. Faça revezamento, com uma passagem explícita: "A partir de agora, Júlia coordena."

## Escreva tudo no canal

Cada ação e cada descoberta, com o horário:

```text
14:07  alerta ComprasFalhando
14:11  Ana: conexões do banco em 100 de 100
14:13  incidente nível 1, Bia coordena
14:16  Caio: publicação 2.31 às 14:02 mudou o tamanho do conjunto de conexões
14:19  voltando para a 2.30
14:23  erros caindo
14:40  estável há 15 minutos, encerrado
```

Isso evita que duas pessoas façam a mesma coisa, permite que alguém entre no meio sem interromper e será a base da análise depois.

Antes de executar algo arriscado, anuncie: "Vou reiniciar o banco em um minuto. Alguém se opõe?". Esses sessenta segundos já evitaram muito desastre.

## Falando com quem está fora

Ruim:

> Estamos enfrentando instabilidade devido a um esgotamento do pool de conexões.

Bom:

> Desde as 14h05, parte das compras não é concluída. Nenhuma cobrança indevida foi feita. Já identificamos a causa provável e estamos corrigindo. Próxima atualização às 14h45.

Diga o que a pessoa sente, se há algo que ela deva fazer e quando haverá notícia. Não prometa prazo de solução que você não tem.

## Encerrar

Estável por um tempo definido, com os números de volta ao normal. Avise que acabou, agradeça e marque a análise para os próximos dias, com a memória ainda fresca.
