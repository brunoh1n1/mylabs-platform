Deixar uma máquina corrigir sozinha é tentador. É também assim que um problema pequeno vira um grande. A diferença está nas condições que você exige **antes** de agir.

## O que pode ser automático

Uma ação é boa candidata quando é:

- **pequena**: um processo, uma máquina;
- **reversível**, ou sem efeito duradouro;
- **idempotente**: repetir não piora;
- **conhecida**: o time já fez à mão muitas vezes, com sucesso.

| Ação | Automática? |
|---|---|
| reiniciar uma instância de várias | sim, com limite |
| aumentar réplicas até um teto | sim |
| voltar a última versão | sim, se houver sinal claro |
| apagar dados para liberar espaço | não |
| trocar o banco principal | com aprovação |
| mudar regra de rede | com aprovação |

## Freios

**Limite de vezes.** No máximo três reinícios por hora. Se precisou do quarto, o problema é outro, e uma pessoa deve olhar.

**Limite de alcance.** Nunca mais que 20% das instâncias ao mesmo tempo. Uma medida errada não pode derrubar o sistema inteiro.

**Conferir depois.** Agiu? Espere e verifique se melhorou. Se não, desfaça e chame alguém.

**Trava.** Duas automações atuando na mesma coisa brigam. Uma escala para cima, e a outra, para baixo.

**Pausa.** Durante um incidente com pessoas trabalhando, a automação para. Nada confunde mais que um sistema que muda sozinho enquanto você investiga.

## O caminho do pull request

Para mudanças de configuração, a melhor forma de um agente agir é **propor**: ele abre um *pull request* com a alteração, a evidência e o plano de volta. Uma pessoa revisa, a pipeline testa, e o histórico fica no Git.

Não é tão rápido quanto agir direto, mas usa controles que já existem e em que o time confia. Comece por aqui.

```markdown
**Problema:** pagamentos sem memória 3 vezes em 1 h (código 137)
**Evidência:** pico de 498 MB, com limite de 512 MB
**Mudança:** limite de 512 MB para 768 MB
**Volta:** reverter este pedido
**Risco:** baixo; há 6 GB livres no nó
```

## O perigo de esconder

Uma automação que reinicia o serviço a cada hora mantém tudo verde e esconde um vazamento de memória por meses. Toda correção automática deve gerar um **registro visível**, e a repetição deve virar uma tarefa para o time.

A meta não é um sistema que se conserta. É um que precisa ser consertado cada vez menos.

## Quando der errado

Vai dar. Trate como qualquer incidente: linha do tempo, sem culpados, e a pergunta "que freio faltou?". Acrescente o freio, e não só um pedido mais caprichado ao modelo.
