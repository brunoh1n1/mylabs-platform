Terraform, Ansible, Kubernetes e GitOps parecem ferramentas muito diferentes. Por baixo, todas aplicam a mesma ideia: comparar o que se **quer** com o que **existe** e agir só na diferença. Entenda isso uma vez, e as quatro ficam mais fáceis.

## O ciclo

```text
desejado = ler_arquivos()
atual    = consultar_o_mundo()
plano    = comparar(desejado, atual)
aplicar(plano)
```

A comparação produz três listas:

- existe no desejado e não no atual: **criar**;
- existe nos dois, com diferenças: **alterar**;
- existe no atual e não no desejado: **remover**.

Em Python, a parte central tem poucas linhas:

```python
def planejar(desejado: dict, atual: dict) -> list[tuple]:
    plano = []
    for nome in sorted(desejado.keys() | atual.keys()):
        if nome not in atual:
            plano.append(("criar", nome))
        elif nome not in desejado:
            plano.append(("remover", nome))
        elif desejado[nome] != atual[nome]:
            plano.append(("alterar", nome))
    return plano
```

## Por que separar planejar de aplicar

Com as duas etapas separadas, você ganha o "modo ensaio" de graça: calcular e mostrar, sem fazer. E pode testar a parte difícil, a decisão, sem mexer em nada.

## A prova da idempotência

Depois de aplicar, planeje de novo. O plano deve sair **vazio**. Se não sair, há um defeito: ou a aplicação não fez o que disse, ou a comparação enxerga uma diferença que não existe, como a ordem de uma lista ou `"80"` contra `80`.

Esse é o melhor teste de qualquer automação desse tipo.

## Remover é diferente

Criar o que falta é seguro. Remover o que sobra pode apagar algo que alguém criou por um bom motivo. As ferramentas usam proteções que vale copiar:

- só removem o que **elas mesmas** criaram, identificado por uma marca;
- exigem uma opção explícita, como o `--prune` do `kubectl`;
- recusam quando a quantidade é absurda. Se o arquivo desejado veio vazio por engano, o plano seria apagar tudo.

## Uma vez ou para sempre

O Terraform compara quando você manda. O Kubernetes compara **o tempo todo**: se você apaga um contêiner, ele percebe em segundos e cria outro. Esse laço permanente se chama *reconciliação*.

O **GitOps** leva a ideia ao limite. Um programa dentro do cluster observa um repositório Git e mantém o sistema igual a ele. Ninguém aplica nada à mão. Para mudar produção, faz-se um commit. Para voltar atrás, `git revert`. E uma alteração manual é desfeita em minutos, sozinha.

## Onde isso falha

- **Dados** não são estado declarável. Você descreve o banco, não as linhas dentro dele.
- **Ordem** às vezes importa, como em mudanças de esquema que precisam acontecer antes da versão nova.
- **O mundo muda sozinho**: certificados expiram, versões são descontinuadas. O texto pode continuar igual, e a aplicação começar a falhar.
