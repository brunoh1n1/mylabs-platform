Antes de escrever permissões, é preciso saber **quem** as recebe. Boa parte dos problemas de acesso nasce de usar o tipo errado de identidade.

## O endereço de tudo: o ARN

Cada coisa na AWS tem um nome único:

```text
arn:aws:iam::111122223333:role/publicador
arn:aws:s3:::relatorios/2026/janeiro.csv
arn:aws:ec2:sa-east-1:111122223333:instance/i-0abc
```

A ordem é `arn:partição:serviço:região:conta:recurso`. Alguns campos ficam vazios: o IAM é global, sem região, e o nome de um balde é único no mundo, sem conta.

## Os tipos de identidade

**Usuário raiz.** Nasce com a conta e pode tudo, inclusive encerrá-la. Ative a segunda etapa com uma chave física, não crie chaves de acesso para ele e guarde-o para emergências.

**Usuário do IAM.** Tem senha ou chave de acesso **permanente**. Foi o padrão durante anos. Hoje é a exceção, para sistemas antigos que não sabem fazer diferente.

**Papel** (*role*). Não tem senha. Quem tem autorização o **assume** e recebe credenciais que valem de 15 minutos a 12 horas. Serve para pessoas, programas, máquinas e outras contas.

**Identidade federada.** A pessoa entra com a conta da empresa, e o provedor a leva a um papel. Ela sai da empresa, a conta é desligada em um só lugar, e o acesso à nuvem acaba junto. É o que o IAM Identity Center organiza.

## Qual usar

| Quem | Use |
|---|---|
| pessoas | federação, com papéis |
| programa em uma máquina da nuvem | papel ligado à máquina |
| função ou contêiner | papel da própria tarefa |
| pipeline fora da nuvem | federação por OIDC |
| outra empresa | papel, com identificador externo |
| sistema antigo, sem alternativa | usuário, com chave trocada periodicamente |

## Dois lados de um papel

Um papel tem **duas** políticas, e confundi-las é um clássico:

- a de **confiança** diz **quem pode vestir** o crachá;
- a de **permissão** diz **o que o crachá abre**.

Um "acesso negado" ao assumir um papel é problema da primeira. Depois de assumido, é da segunda.

## Grupos

Dê permissões a grupos ou papéis, por função: `financeiro-leitura`, `publicacao`. Permissão dada direto a uma pessoa vira herança esquecida: ela muda de área e leva tudo junto. Depois de cinco anos, tem acesso a cinco áreas.

## Contas separadas

A fronteira mais forte da nuvem é a **conta**. Um erro na conta de testes não alcança a de produção. Empresas bem organizadas usam muitas contas, uma por ambiente ou por sistema, reunidas em uma organização. O custo de criar mais uma é zero.

## Um vocabulário comum

Os outros provedores têm as mesmas ideias com nomes diferentes. Neste curso, usamos o formato da AWS, o mais comum em materiais e provas. O módulo 9 faz a ponte com Azure, Google Cloud e Kubernetes.
