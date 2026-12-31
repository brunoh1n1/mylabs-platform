Você tem as peças. Este texto trata de como colocá-las em uma empresa de verdade, sem começar grande demais.

## Uma ordem que funciona

| Mês | Entregue | Meça |
|---|---|---|
| 1 | nomes padronizados e alertas agrupados | alertas por plantão |
| 2 | registro de mudanças, exibido ao lado do alerta | tempo até achar a causa |
| 3 | moldes novos de erro anexados ao alerta | quantas vezes ajudou |
| 4 | busca de roteiros a partir do alerta | perguntas sem resultado |
| 5 | resumo por modelo, em modo sombra | precisão em casos reais |
| 6 | resumo visível ao plantão | opinião de quem usou |

Repare que o modelo de linguagem só entra no quinto mês, e que os quatro primeiros já valem sozinhos.

## Uma equipe, um serviço

Escolha **um** serviço, com um time que queira participar e incidentes frequentes. Um serviço que nunca falha não ensina nada. Um time que não quer vai ignorar o resultado.

## A arquitetura mínima

```text
alerta → fila → coletor → correlação → resumo → canal do plantão
                   │           │           │
               registros   mapa e     modelo, com
               métricas    mudanças   conferência
```

- A **fila** segura uma tempestade de alertas.
- O **coletor** só lê, com credencial própria.
- Cada etapa acrescenta campos ao mesmo registro. Se uma falhar, a seguinte trabalha com o que tem.
- O alerta original vai para o plantão por **outro caminho**, sem depender de nada disso.

## O formato da mensagem

```markdown
**Causa provável:** banco · **Afetados:** loja, pagamentos
**Mudança:** m2, 7 min antes do primeiro alerta
**Evidência:** `ERRO limite de conexoes atingido` (412 vezes, nova hoje)
**Não verificado:** rede entre os nós
**Roteiro:** Banco: conexões no limite (revisado há 12 dias)
```

Cinco linhas, com o que não foi verificado incluído. Depois do incidente, dois botões: "ajudou" e "atrapalhou".

## O que costuma dar errado

- **Começar pela ferramenta.** Compra-se a plataforma, e os dados continuam bagunçados.
- **Prometer que vai prever tudo.** Prometa reduzir ruído e achar mudanças. É verdade, e já é muito.
- **Um time isolado.** Quem faz plantão precisa participar desde o primeiro dia.
- **Ninguém é dono.** Regras envelhecem, serviços mudam. Reserve tempo toda semana.

## Para continuar

- Troque os dados do curso pelos de um serviço seu, em casa ou no trabalho, **com autorização**.
- Escreva três roteiros no formato do módulo 7.
- Guarde os próximos vinte incidentes como casos de avaliação.

Ao fim, você terá algo raro: uma automação que sabe dizer quanto acerta.
