Quase toda norma de segurança exige revisar acessos periodicamente. Quase toda revisão é um ritual em que alguém clica em "aprovar tudo". Dá para fazer melhor.

## O relatório de credenciais

A AWS gera uma planilha com todos os usuários da conta:

```bash
aws iam generate-credential-report
aws iam get-credential-report --query Content --output text | base64 -d
```

Procure:

- usuário raiz com chave de acesso: **remova hoje**;
- senha sem segunda etapa;
- chave ativa há mais de 90 dias sem troca;
- senha ou chave sem uso há mais de 90 dias;
- duas chaves ativas para o mesmo usuário, sinal de uma troca que ficou pela metade.

## Último uso

O IAM informa quando cada **serviço** foi usado por um papel pela última vez, e, para vários deles, cada ação:

```bash
aws iam generate-service-last-accessed-details --arn arn:aws:iam::111122223333:role/relatorios
```

Se o papel pode usar 40 serviços e tocou em 3 no último ano, há 37 para remover com pouca discussão.

Cuidado com o que é raro e importante: fechamento anual, plano de desastre, auditoria. Marque essas permissões com uma etiqueta e um comentário, para que ninguém as corte por parecerem mortas.

## Uma revisão que funciona

1. **Reduza a lista.** Trate sozinho o que é óbvio: sem uso, pessoa desligada, duplicado.
2. **Pergunte a quem sabe.** O gestor direto conhece o trabalho, e a equipe de segurança, não.
3. **Mostre só a exceção**, com contexto: "Ana, do financeiro, tem acesso de escrita à folha e não usou em 6 meses. Sugestão: remover."
4. **Silêncio remove.** Sem resposta em 10 dias, o acesso é suspenso. O padrão contrário eterniza tudo.
5. **Prove que foi feito.** Guarde quem decidiu, quando e o que mudou.

## Entrada, mudança e saída

O maior volume de acesso indevido vem do **meio**: a pessoa muda de área e acumula. Trate a mudança como saída seguida de entrada: remova tudo e conceda o novo.

Na saída, a ordem é: desativar a identidade central, encerrar sessões, revogar chaves e tokens, e só depois tratar de arquivos e e-mail. Tudo no mesmo dia.

## Separação de funções

Algumas combinações não deveriam estar na mesma pessoa:

- cadastrar fornecedor **e** aprovar pagamento;
- escrever código **e** publicá-lo sem revisão;
- administrar o sistema **e** os registros que o vigiam.

Uma revisão que olha cada acesso isolado nunca encontra isso. Escreva as combinações proibidas e verifique por programa.

## Meça

Acompanhe poucos números, todo mês: quantas chaves permanentes existem, quantas identidades não são usadas há 90 dias, que parte das permissões concedidas é usada de fato. Se os três caem, o programa funciona.
