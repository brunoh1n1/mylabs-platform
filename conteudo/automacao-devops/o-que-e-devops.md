DevOps não é um cargo nem uma ferramenta. É a resposta a um problema antigo: quem desenvolve é cobrado por mudar, quem opera é cobrado por manter estável, e os dois trabalham um contra o outro.

## A ideia central

A mesma equipe é responsável por criar **e** por manter funcionando. Com isso, muda o que ela considera importante. Quem é acordado de madrugada pelo próprio código passa a escrever registros melhores.

Três práticas sustentam essa mudança:

1. **Entregas pequenas e frequentes.** Uma mudança de 50 linhas que dá errado é fácil de entender. Uma de 5.000, publicada por trimestre, não.
2. **Automação de tudo o que se repete.** Testar, empacotar, publicar, voltar atrás.
3. **Informação rápida sobre o resultado.** Se algo piorou, a equipe sabe em minutos, e não pelo cliente.

## Como saber se está funcionando

Pesquisas com milhares de equipes chegaram a quatro medidas que andam junto com bons resultados:

| Medida | Pergunta |
|---|---|
| Frequência de publicação | de quanto em quanto tempo publicamos? |
| Tempo até produção | quanto leva do commit até o usuário? |
| Taxa de falha | que parte das publicações causa problema? |
| Tempo de recuperação | quanto demora para voltar ao normal? |

O achado mais interessante é que velocidade e estabilidade **não competem**. As equipes que publicam mais também quebram menos, porque fazem mudanças menores e treinam a recuperação todos os dias.

Use essas medidas para comparar a equipe com ela mesma ao longo do tempo. Se virarem meta individual ou ranking, as pessoas vão otimizar o número, e não o trabalho.

## Por onde começar

Não compre uma ferramenta. Pegue o último trabalho entregue e anote cada etapa, com o tempo gasto **fazendo** e o tempo **esperando**. Quase sempre, a espera é a maior parte: aprovação, janela de mudança, alguém que sabe o passo secreto.

Ataque a maior espera, automatize e repita.

## O que automatizar primeiro

Pergunte, para cada tarefa: com que frequência acontece, quanto tempo toma e quanto custa quando sai errada? Uma tarefa mensal de cinco minutos pode esperar. Uma publicação semanal que toma duas horas e às vezes derruba o site, não.

Antes de automatizar, simplifique. Um processo ruim automatizado produz resultados ruins mais depressa.

## O que vem neste curso

Você vai montar as peças uma a uma: scripts confiáveis, tarefas padronizadas, conversa com APIs, pipelines, testes, contêineres, infraestrutura descrita em texto e publicação com verificação. No projeto final, elas se juntam.
