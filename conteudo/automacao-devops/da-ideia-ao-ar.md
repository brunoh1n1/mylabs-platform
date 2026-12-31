Este texto junta o curso inteiro em um mapa. Use-o para montar a entrega de um projeto seu, em ordem de retorno pelo esforço.

## Nível 1: repetível

- Código no Git, com a `main` protegida.
- Um comando para testar e um para publicar.
- Instruções que uma pessoa nova consegue seguir.

Boa parte das equipes ganha mais aqui que em qualquer ferramenta sofisticada.

## Nível 2: automático

- A pipeline roda os testes em todo pull request.
- Ao entrar na `main`, gera um pacote com versão.
- O mesmo pacote vai para teste e depois para produção.

## Nível 3: seguro

- Verificação depois de publicar.
- Volta automática.
- Infraestrutura descrita em texto.
- Segredos temporários, sem chaves guardadas.

## Nível 4: gradual

- Tráfego dividido entre versões.
- Chaves de configuração para lançar separado de publicar.
- Critérios automáticos para avançar ou voltar.

Não pule níveis. Canário sem testes confiáveis só encontra os defeitos usando os seus clientes.

## Erros que se repetem

**Copiar a pipeline de uma empresa enorme.** Ela resolve problemas de milhares de pessoas. O seu projeto de quatro pessoas herda o custo sem ter o problema.

**Automatizar a exceção.** Aquele caso que acontece uma vez por ano consome semanas de trabalho. Deixe um roteiro escrito.

**Pipeline que só uma pessoa entende.** Se ela sair de férias, ninguém publica. A pipeline passa por revisão como qualquer código e deve ser legível.

**Medir a quantidade, e não o resultado.** Mil testes e cinquenta jobs não dizem nada. As quatro medidas do primeiro módulo dizem.

## Dívida de automação

Automação também envelhece. Versões de ferramentas são descontinuadas, certificados vencem, o script que "sempre funcionou" para no dia em que a senha muda. Reserve um tempo por mês para:

1. atualizar as dependências da pipeline;
2. remover etapas que ninguém mais usa;
3. testar a volta e a restauração do backup;
4. reler o roteiro de emergência.

## Perguntas para o seu projeto

- Quanto tempo leva uma correção de uma linha para chegar ao usuário?
- Quem pode publicar? E se essa pessoa estiver viajando?
- Qual versão está no ar neste momento? Como você sabe?
- Quando foi a última vez que a volta foi testada?

Se alguma resposta incomodou, você já sabe qual é a próxima tarefa.
