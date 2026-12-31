Com um mapa de quem depende de quem, um incidente com doze serviços vira um incidente com um serviço e onze consequências.

## O grafo

Cada serviço é um ponto, e cada dependência, uma seta:

```json
{
  "loja": ["pagamentos", "busca"],
  "pagamentos": ["banco", "fila"],
  "busca": ["indice"],
  "banco": [], "fila": [], "indice": []
}
```

Duas perguntas saem daí:

- **De quem este serviço depende?** Siga as setas. É a busca pela **causa**.
- **Quem depende deste serviço?** Siga ao contrário. É o tamanho do **impacto**.

## Andar pelo grafo

```python
def alcancaveis(inicio, deps):
    vistos, pendentes = set(), list(deps.get(inicio, []))
    while pendentes:
        atual = pendentes.pop()
        if atual not in vistos:
            vistos.add(atual)
            pendentes += deps.get(atual, [])
    return vistos
```

O conjunto `vistos` não é detalhe. Sistemas reais têm **ciclos**: A chama B, que chama A. Sem ele, o programa nunca termina.

## A raiz provável

Um serviço em alerta é raiz provável se **nada** de que ele depende, direta ou indiretamente, está em alerta.

Pode haver mais de uma raiz. São dois problemas independentes, ou algo em comum fora do mapa: a rede, o DNS, a mesma máquina. Várias raízes sem relação, no mesmo minuto, apontam para a infraestrutura.

Em um ciclo todo em alerta, nenhum serviço atende à regra. Mostre o grupo inteiro e diga que não foi possível separar.

## De onde vem o mapa

| Fonte | Vantagem | Problema |
|---|---|---|
| escrito à mão | começa hoje | envelhece |
| rastros distribuídos | reflete o uso real | só vê o que foi instrumentado |
| malha de serviços | automático | não vê o que está fora dela |
| conexões de rede | vê tudo | difícil dar nome |

Comece à mão, com os dez serviços principais. Depois, compare com os rastros uma vez por mês. As diferenças costumam surpreender o próprio time.

## Falhas que o mapa não mostra

**O silêncio.** O serviço que caiu por completo pode não emitir alerta nenhum. Os que dependem dele reclamam, e ele não. Se três serviços em alerta têm uma dependência em comum **sem** alerta, desconfie dela.

**O caminho inverso.** Um cliente que envia pedidos demais derruba o serviço de que depende. A causa está **acima**. O sinal é o aumento de tráfego antes do erro.

Um bom programa de correlação aponta candidatos e mostra o motivo. Quando diz só "a causa é X", a primeira resposta errada acaba com a confiança.
