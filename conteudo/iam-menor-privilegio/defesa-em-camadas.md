Nenhuma política é perfeita, e alguém vai errar. O desenho da conta precisa supor o erro e limitar as consequências.

## A estrutura de contas

```text
organização
├── gerenciamento     (vazia, quase ninguém entra)
├── segurança
│   ├── registros     (auditoria de todas as contas, só acréscimo)
│   └── ferramentas
├── produção
│   ├── loja
│   └── financeiro
└── testes
```

Um administrador da conta `loja` não alcança os registros que mostrariam o que ele fez. Essa separação vale mais que dezenas de políticas.

## As barreiras que toda organização deveria ter

- Ninguém desliga nem altera o CloudTrail e o GuardDuty.
- Ninguém sai da organização.
- O usuário raiz das contas membro não é usado.
- Só as regiões necessárias.
- Bloqueio de acesso público do S3 sempre ligado.
- Chaves de acesso permanentes proibidas, com exceções registradas.

## Acesso com prazo

Ninguém precisa ser administrador às 3h da tarde de uma terça comum. O modelo *just in time*:

1. a pessoa pede, com o motivo;
2. alguém aprova, ou uma regra aprova sozinha se houver um incidente aberto;
3. o acesso vale por uma hora;
4. tudo é registrado.

Além de reduzir o risco, isso muda o comportamento: quem precisa pedir pensa se precisa mesmo.

## A porta de emergência

E se o provedor de identidade cair? Você precisa de uma conta *break glass*, que não depende dele:

- senha longa, dividida em envelopes lacrados ou em cofres separados;
- chave física como segunda etapa, guardada em outro lugar;
- **alerta imediato** a várias pessoas em qualquer uso;
- teste a cada três meses.

Uma porta de emergência nunca testada é decoração. Uma sem alerta é uma porta dos fundos.

## Perímetro de dados

Três perguntas para cada acesso a dados sensíveis:

- **Quem?** Só identidades da minha organização (`aws:PrincipalOrgID`).
- **O quê?** Só recursos da minha organização (`aws:ResourceOrgID`).
- **De onde?** Só redes esperadas (`aws:SourceVpc`, `aws:SourceIp`).

A segunda é a menos conhecida e impede um truque comum: a pessoa com acesso legítimo copia os dados para um balde **dela**, em outra conta.

## Sinais que merecem alerta

| Evento | Por quê |
|---|---|
| uso do usuário raiz | quase nunca é legítimo |
| criação de usuário ou de chave | persistência |
| mudança em política ou confiança | escalada |
| muitos `AccessDenied` seguidos | alguém explorando |
| credencial de máquina usada **fora** da AWS | roubo |
| `StopLogging`, `DeleteTrail` | apagando rastros |

São seis regras. Se você só puder criar seis, que sejam estas.
