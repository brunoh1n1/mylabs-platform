JSON e YAML são as línguas da automação. O primeiro é o que os programas trocam entre si. O segundo é o que as pessoas escrevem em configurações.

## jq em uma página

Considere esta resposta:

```json
{"total": 3, "itens": [
  {"nome": "web-1", "cpu": 35, "tags": ["prod"]},
  {"nome": "web-2", "cpu": 91, "tags": ["prod", "critico"]},
  {"nome": "dev-1", "cpu": 12, "tags": []}
]}
```

| Quero | Filtro |
|---|---|
| um campo | `.total` |
| cada item da lista | `.itens[]` |
| só os nomes | `.itens[].nome` |
| quem passa de 80 | `.itens[] \| select(.cpu > 80)` |
| quem tem a tag prod | `.itens[] \| select(.tags \| index("prod"))` |
| quantos são | `.itens \| length` |
| a média | `[.itens[].cpu] \| add / length` |
| outra estrutura | `.itens[] \| {nome, uso: .cpu}` |
| uma tabela | `.itens[] \| [.nome, .cpu] \| @csv` |

A opção `-r` tira as aspas dos textos, o que quase sempre é o que você quer em um script. A `-e` faz o `jq` sair com erro se o resultado for `false` ou `null`, ótima para conferências.

## Do shell para o jq, com segurança

Não monte o filtro colando variáveis:

```bash
jq ".itens[] | select(.nome == \"$nome\")" dados.json   # quebra com aspas
jq --arg n "$nome" '.itens[] | select(.nome == $n)' dados.json   # certo
```

Para **criar** JSON, a mesma regra. Nunca monte com `echo`:

```bash
jq -n --arg nome "$nome" --argjson cpu 35 '{nome: $nome, cpu: $cpu}'
```

O `--arg` passa sempre texto. O `--argjson` passa números, listas e booleanos.

## YAML: legível e cheio de armadilhas

```yaml
pais: NO        # em leitores antigos, vira o booleano false
versao: 1.10    # vira o número 1.1
porta: "8080"   # texto
hora: 12:30     # em alguns leitores, vira 750
```

Regra simples: **coloque entre aspas** tudo que é texto e poderia parecer outra coisa. Versões, siglas, horários e códigos.

Outros pontos:

- O recuo é com espaços. Tabulação é proibida.
- `|` preserva as quebras de linha, bom para scripts. `>` junta tudo em uma linha.
- `---` separa vários documentos no mesmo arquivo.

## Leia YAML com segurança

Em Python, use sempre a versão segura:

```python
import yaml

dados = yaml.safe_load(open("config.yaml"))
```

O `yaml.load` sem cuidado pode **executar código** embutido no arquivo. Se a configuração vem de fora, isso é uma porta aberta.

## Valide cedo

```bash
jq empty dados.json && echo "JSON válido"
python3 -c 'import sys, yaml; yaml.safe_load(sys.stdin)' < config.yaml
```

Coloque essa conferência no começo da pipeline. Um erro de vírgula deve custar cinco segundos, e não uma publicação pela metade.
