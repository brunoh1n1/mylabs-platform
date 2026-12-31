Planejar capacidade é responder a três perguntas: quanto usamos, quanto vamos usar e quanto aguentamos. Com as três, a conta de servidores é uma divisão.

## Por que não usar 100%

Quando os pedidos chegam em horários irregulares, a fila cresce muito antes de o recurso se esgotar. Em um modelo simples, com um atendente, a espera média é:

```text
espera = atendimento × uso ÷ (1 − uso)
```

A 50% de uso, a espera é igual ao atendimento. A 90%, é nove vezes maior. O gráfico é quase plano e, de repente, vira uma parede. Por isso, trabalhe com um alvo de 60% a 70% no pico.

Sistemas reais têm vários atendentes e ficam um pouco melhores que isso, mas a forma da curva é a mesma.

## A lei de Little

```text
quantidade no sistema = taxa de chegada × tempo de permanência
```

Vale para quase tudo: pedidos, filas de banco, gente em um restaurante. Exemplos de uso:

- 200 pedidos por segundo, cada um com 50 ms de banco: 200 × 0,05 = **10 conexões** ocupadas, em média.
- A mesma carga, mas o banco ficou lento e leva 1 segundo: 200 conexões. Se o limite é 100, o sistema para. **A lentidão consome capacidade**, mesmo sem um único usuário a mais.

## Teste de carga

1. Use um ambiente parecido com o de produção, com volume de dados realista. Um banco vazio é sempre rápido.
2. Misture as operações na proporção real.
3. Aumente em degraus e espere estabilizar em cada um.
4. Anote pedidos por segundo, p95 e uso de cada recurso.

O limite útil não é onde o sistema cai: é o **último degrau em que a meta de latência ainda é cumprida**.

Repare no que satura primeiro. Se foi o banco, dobrar os servidores da aplicação não ajuda. Às vezes, até piora, por abrir mais conexões.

## Quantos servidores

```text
necessários = arredonda para cima (pico previsto ÷ limite por servidor)
total       = necessários + 1
```

O "+1" cobre a falha ou a manutenção de um. Se o sistema fica em três zonas e precisa sobreviver à perda de uma, as **duas** restantes têm de aguentar o pico sozinhas.

## Prever o crescimento

Para um disco que cresce em ritmo constante, a conta é direta: espaço livre ÷ crescimento por dia. Para o movimento, compare com o mesmo período do ano anterior e converse com quem planeja as campanhas. Nenhum gráfico sabe que haverá um comercial na televisão.

## Escala automática

Ajuda muito e não dispensa a conta:

- máquinas novas levam minutos para ficar prontas, e um pico pode levar segundos;
- sempre defina um **máximo**, para que um defeito ou um ataque não vire uma fatura enorme;
- o banco raramente escala junto.
