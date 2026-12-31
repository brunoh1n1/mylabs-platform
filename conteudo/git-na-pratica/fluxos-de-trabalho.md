Não existe fluxo de trabalho perfeito, existe o que combina com a forma como a sua equipe publica. Conheça os três mais comuns e escolha o mais simples que resolva.

## Trunk-based: tudo perto da main

Todos integram na `main` ao menos uma vez por dia, com branches de poucas horas. O que ainda não está pronto fica escondido atrás de uma chave de configuração, a *feature flag*.

**Bom para** equipes com testes automáticos confiáveis e publicação frequente.
**Exige** disciplina: a `main` precisa estar sempre publicável.

## GitHub Flow: branch, revisão, main

1. Crie um branch a partir da `main`.
2. Trabalhe e abra um pull request.
3. Revisão e testes.
4. Junte e publique.

É o anterior com uma parada obrigatória para revisão. Serve para a maioria das equipes de aplicações web. **Na dúvida, comece por aqui.**

## Git Flow: vários branches fixos

Há `main`, `develop`, branches de funcionalidade, de lançamento e de correção urgente. Cada mudança percorre um caminho definido.

**Bom para** programas com várias versões em uso ao mesmo tempo, como aplicativos instalados no cliente.
**Custa** cerimônia e merges. Para um site que publica todo dia, é peso sem retorno.

## Um branch por ambiente: cuidado

Parece natural ter os branches `dev`, `homologacao` e `producao`. O problema aparece com o tempo: eles divergem. Uma correção entra em um e é esquecida no outro, e ninguém sabe se o que foi testado é o que foi publicado.

Prefira gerar **um pacote** a partir da `main` e promover o mesmo pacote de um ambiente para o outro. Muda a configuração, não o código.

## Correção urgente

A produção roda a `v1.4.0`, e a `main` já tem novidades não testadas. O caminho:

```bash
git switch -c correcao-login v1.4.0   # parte do que está NO AR
# corrige e faz o commit
git tag -a v1.4.1 -m "Corrige login com senha vazia"
git push origin correcao-login v1.4.1
```

E o passo que todo mundo esquece:

```bash
git switch main
git cherry-pick correcao-login
```

Sem ele, a próxima versão sai da `main` e traz o defeito de volta. O cliente vê reaparecer um problema que você já tinha resolvido, e é difícil explicar.

## Feature flags

```python
if ativo("novo_checkout", usuario):
    return novo_checkout(carrinho)
return checkout(carrinho)
```

O código novo vai para produção desligado. Você liga para a equipe interna, depois para 5% dos usuários, depois para todos. Se algo der errado, desliga sem publicar nada.

O preço é a limpeza. Cada chave é um caminho a mais para testar. Quando a novidade estiver estável, remova a chave e o caminho antigo.
