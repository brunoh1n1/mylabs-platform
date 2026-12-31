Pull request, ou merge request no GitLab, é um pedido: "olhem o meu trabalho antes de ele entrar". A ferramenta é simples. O que faz diferença é o comportamento das pessoas.

## Para quem pede

**Mantenha pequeno.** Uma mudança de 100 linhas recebe comentários úteis. Uma de 2.000 recebe um "parece bom". Se o trabalho é grande, divida em etapas que façam sentido sozinhas.

**Revise você primeiro.** Abra a própria página do pull request e leia como se fosse de outra pessoa. É impressionante o que se encontra.

**Escreva uma descrição que economize tempo:**

```text
O que muda
  O upload recusa arquivos acima de 10 MB.

Por quê
  Dois arquivos de 400 MB derrubaram o servidor na terça-feira.

Como testar
  Envie um arquivo de 11 MB. Deve aparecer a mensagem de limite.

Atenção
  Mudei a configuração do proxy. Olhem com cuidado o arquivo nginx.conf.
```

A última parte vale ouro: mostra onde você mesmo tem dúvida.

## Para quem revisa

Procure nesta ordem:

1. **Resolve o problema certo?** Um código perfeito para o problema errado é desperdício.
2. **Quebra alguma coisa?** Pense em entradas vazias, erros de rede e duas pessoas ao mesmo tempo.
3. **É seguro?** Dados de fora são conferidos? Há algum segredo no código?
4. **Dá para entender?** Se você precisou de uma explicação, quem vier depois também vai precisar.
5. **Estilo.** Deixe para a ferramenta automática.

Comente o código, e não a pessoa. Compare:

> Você esqueceu de tratar o erro.

> Se a API demorar mais de 30 segundos, o que acontece aqui? Acho que a exceção sobe sem tratamento.

A segunda forma ensina, abre espaço para uma resposta e admite que você pode estar errado. Diga também o que ficou bom. E deixe claro o que é obrigatório e o que é sugestão.

## Proteções da main

As plataformas permitem exigir, antes de juntar:

- ao menos uma aprovação;
- testes automáticos aprovados;
- branch atualizado com a main;
- proibição de `push --force` e de envio direto.

Ligue todas. Elas valem inclusive para quem administra o projeto. A pressa de sexta à noite é exatamente a situação para a qual foram feitas.

## Três formas de juntar

| Botão | Resultado na main |
|---|---|
| Merge commit | todos os commits e mais um que os une |
| Squash and merge | um único commit com tudo |
| Rebase and merge | os commits em linha reta, sem união |

O *squash* é o mais usado em equipes: a main fica com um commit por assunto, e cada um pode ser desfeito sozinho. Escolham um e usem sempre o mesmo.
