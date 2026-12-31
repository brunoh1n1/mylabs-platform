Um agente junta três coisas: um modelo, um conjunto de ferramentas e um laço. A inteligência está no modelo. A **segurança** está no seu código.

## O laço

```python
historico = [pedido]
for _ in range(MAX_PASSOS):
    escolha = decidir(historico)  # o modelo
    if "final" in escolha:
        return escolha["final"]
    resultado = executar(escolha)  # o seu código
    historico.append(resultado)
```

O `MAX_PASSOS` não é opcional. Agentes repetem a mesma consulta, andam em círculos e gastam dinheiro.

## Ferramentas pequenas

Ruim: `executar_comando(texto)`. Pode tudo, e não há como conferir.

Boas: `ver_log(servico, minutos)`, `ver_metrica(nome, periodo)`, `listar_mudancas(servico)`. Fazem uma coisa, têm argumentos simples e podem ser validadas.

Valide cada argumento como se viesse de um desconhecido, porque pode ter vindo:

```python
if servico not in CATALOGO:
    return "erro: serviço desconhecido"
```

Comparar com o catálogo resolve de uma vez nomes estranhos, `../../etc/passwd` e comandos embutidos.

## O retorno também importa

- **Limite o tamanho.** Um registro de 50 MB estoura a entrada e o orçamento.
- **Limpe** segredos e dados pessoais.
- **Erros claros**: "serviço desconhecido; os válidos são a, b, c" ajuda o modelo a se corrigir.

## Injeção de instruções

O agente lê texto que outros escreveram: registros, chamados, páginas. Esse texto pode conter ordens. Avisar no pedido que "aquilo é dado" ajuda, e **não é garantia**. Trabalhe supondo que o modelo pode ser convencido. Pergunte: se ele fizer o pior possível com as ferramentas que tem, o que acontece?

Há uma combinação que merece cuidado especial. Evite que o mesmo agente tenha, ao mesmo tempo:

1. acesso a dados sensíveis;
2. leitura de conteúdo de fora;
3. um meio de enviar informação para fora.

Com as três, um texto malicioso consegue extrair dados. Tire uma.

## Identidade própria

O agente tem a **própria** credencial, com o menor privilégio, e não a de quem o chamou nem a do time. Assim dá para limitar, auditar e desligar em um só lugar.

Tenha um **botão de parar** que qualquer pessoa do plantão possa usar, e teste-o.

## Registre cada passo

Guarde o que ele leu, o que pediu, o que foi permitido e o que foi negado. Uma sequência de pedidos negados é um alerta: ou uma ferramenta está mal descrita, ou alguém está tentando algo.
