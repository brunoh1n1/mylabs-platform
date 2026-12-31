"Na minha máquina funciona" é uma frase verdadeira e inútil. O trabalho aqui é fazer com que todas as máquinas sejam iguais no que importa.

## De onde vêm as diferenças

- **Versão da linguagem**: 3.11 aqui, 3.13 lá.
- **Dependências**: instaladas em semanas diferentes.
- **Variáveis de ambiente** que só existem no seu terminal.
- **Programas do sistema** que você instalou há dois anos e esqueceu.
- **Dados**: o banco local está vazio, o de produção tem oito anos de casos estranhos.

## Trave as dependências

Há dois arquivos com papéis diferentes. Um diz o que você **quer**, com alguma liberdade. O outro registra o que foi **instalado**, com versões exatas, inclusive das dependências das dependências:

| Ecossistema | O que você quer | O que foi instalado |
|---|---|---|
| Node | `package.json` | `package-lock.json` |
| Python | `pyproject.toml` | `uv.lock` ou `requirements.txt` com versões fixas |
| Go | `go.mod` | `go.sum` |

Registre os dois no Git. E, na pipeline, use o comando que **respeita** o arquivo travado: `npm ci`, e não `npm install`. O segundo pode atualizar versões sem avisar.

Travar não é congelar para sempre. Ferramentas como Dependabot e Renovate abrem pull requests com as atualizações, uma por vez, e os testes dizem se pode entrar.

## Configuração vem de fora

O mesmo pacote deve rodar em teste e em produção. O que muda entre eles entra por variáveis de ambiente ou por um arquivo montado na hora:

```python
import os

BANCO = os.environ["BANCO_URL"]  # obrigatória: falha já na partida
TEMPO = int(os.environ.get("TEMPO", "30"))  # opcional, com padrão
```

Repare na primeira linha. Se a variável não existe, o programa para **ao iniciar**, com um erro claro. É muito melhor que descobrir às 23h, no primeiro acesso ao banco.

Nunca escreva `if ambiente == "producao"` espalhado pelo código. Cada ocorrência é um caminho que só roda em produção, ou seja, que nunca foi testado.

## Prepare o ambiente com um comando

```bash
git clone ... && cd projeto && make preparar && make teste
```

Se uma pessoa nova consegue rodar os testes em dez minutos, o projeto está bem cuidado. Peça a quem acabou de chegar que siga as instruções **ao pé da letra** e corrija tudo em que ela travar. Ninguém mais consegue enxergar esses buracos.

## Contêineres ajudam, com um cuidado

Uma imagem leva junto a linguagem e os programas do sistema. Isso elimina a maior parte das diferenças. Restam as que vêm de fora: versão do banco, limites de memória, rede e arquitetura do processador. Uma imagem feita em um notebook ARM pode não rodar em um servidor x86.
