"Eu dei a permissão e continua negado." A frase é tão comum que vale conhecer o caminho completo da decisão.

## O caminho, na mesma conta

1. Junte **todas** as políticas que se aplicam.
2. Há algum `Deny` que combina? **Negado.** Fim.
3. A conta está em uma organização com SCP? Se ela não permite, **negado**.
4. Uma política do **recurso** permite diretamente esta identidade? Em geral, **permitido**.
5. A política da **identidade** permite? Se não, **negado**.
6. Há um **limite de permissões**? Se ele não permite, **negado**.
7. Há uma **política de sessão**? Se ela não permite, **negado**.
8. **Permitido.**

Existem detalhes por tipo de identidade, sobretudo no passo 4, e a documentação da AWS traz o fluxograma. Para o dia a dia, guarde três ideias: a negação vence, os tetos só cortam, e alguém precisa permitir.

## Diagnóstico na ordem certa

A mensagem de erro costuma dizer o tipo:

| A mensagem contém | Significa |
|---|---|
| `no identity-based policy allows` | falta permissão na identidade |
| `explicit deny in a service control policy` | a organização bloqueou |
| `no permissions boundary allows` | o teto não inclui a ação |
| `explicit deny in a resource-based policy` | o balde, a chave ou a fila negou |

No S3, para não revelar se algo existe, a mensagem costuma ser só `Access Denied`. Siga a lista à mão.

## Quem sou eu, afinal?

Antes de investigar a política, confirme a identidade. Muitas vezes o programa está usando outra credencial, encontrada em uma variável de ambiente esquecida:

```bash
aws sts get-caller-identity
```

## Um caso comum: a chave de cifra

A pessoa tem `s3:GetObject` e recebe "acesso negado". O objeto está cifrado com uma chave do KMS, e ela não tem `kms:Decrypt`. São **duas** permissões, em dois serviços, e a chave ainda tem a própria política. Sempre que um dado cifrado não abre, olhe a chave.

## Simular

```bash
aws iam simulate-principal-policy \
  --policy-source-arn arn:aws:iam::111122223333:role/relatorios \
  --action-names s3:GetObject \
  --resource-arns arn:aws:s3:::relatorios/a.csv
```

O simulador mostra qual regra decidiu. Ele tem limitações com SCP e com condições, então confirme com um pedido real em um ambiente de teste.
