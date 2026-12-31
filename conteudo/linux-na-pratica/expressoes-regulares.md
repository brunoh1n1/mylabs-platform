Uma expressão regular descreve um **formato** em vez de uma palavra. Serve para achar qualquer IP, qualquer data, qualquer linha que comece de certo jeito. Parece um código secreto, mas são poucas peças.

## As peças

| Peça | Significa |
|---|---|
| `.` | qualquer caractere |
| `^` | começo da linha |
| `$` | fim da linha |
| `[abc]` | um destes caracteres |
| `[^abc]` | qualquer um, menos estes |
| `[0-9]` | um algarismo |
| `*` | o anterior, zero ou mais vezes |
| `+` | o anterior, uma ou mais vezes |
| `?` | o anterior, zero ou uma vez |
| `{2,4}` | o anterior, de 2 a 4 vezes |
| `a\|b` | a ou b |
| `( )` | agrupa |

Use sempre `grep -E`. Sem o `-E`, várias dessas peças precisam de uma barra invertida na frente, o que confunde.

## Construindo um padrão

Quero achar horários como `02:15:09`. Penso no formato: dois algarismos, dois-pontos, repetidos.

```bash
grep -oE '[0-9]{2}:[0-9]{2}:[0-9]{2}' app.log | head
```

A opção `-o` mostra só o trecho encontrado, e não a linha toda. Com ela, o `grep` vira uma ferramenta de **extração**.

Agora um IP. Uma versão simples, suficiente para ler registros:

```bash
grep -oE '([0-9]{1,3}\.){3}[0-9]{1,3}' acesso.log | sort -u
```

Leia por partes: de um a três algarismos e um ponto, isso três vezes, e mais um grupo de algarismos. O ponto leva uma barra invertida porque, sozinho, significaria "qualquer caractere". Esse padrão aceita `999.999.999.999`, que não é um IP válido. Em um log, tudo bem. Para validar o que um usuário digita, não.

## Âncoras evitam enganos

Procurar `500` em um log de acesso encontra o código de erro, mas também uma resposta de 1500 bytes e um IP com 500 no meio. Diga **onde** o número deve estar:

```bash
grep -E '" 500 ' acesso.log
```

A aspa e os espaços em volta fazem parte do formato da linha e eliminam os falsos resultados. Pensar no contexto é mais eficaz que escrever um padrão sofisticado.

## Guloso por natureza

O `*` e o `+` pegam o **máximo** possível. Na linha `"GET /a" 200 "Mozilla"`, o padrão `".*"` vai da primeira aspa até a última, e não até a próxima. A saída é dizer o que não pode aparecer no meio:

```bash
grep -oE '"[^"]*"' acesso.log | head
```

Lê-se: uma aspa, qualquer coisa que não seja aspa, outra aspa.

## Exemplos para guardar

```bash
grep -vE '^\s*(#|$)' app.conf          # sem comentários nem linhas vazias
grep -E '^(ERRO|FATAL)' app.log        # dois níveis de gravidade
grep -oE 'user=[a-z.]+' auth.log       # extrai o usuário
grep -E '[0-9]{4,}ms' app.log          # tempos de 1000 ms ou mais
```

O primeiro é dos mais úteis: mostra só as linhas que valem de um arquivo de configuração cheio de comentários.

## Quando não usar

Expressão regular é ótima para texto em linhas. É péssima para formatos com estrutura, como JSON, HTML e YAML. Uma chave pode mudar de linha, um valor pode conter aspas, e o padrão quebra em silêncio. Para JSON, use `jq`:

```bash
jq -r '.usuarios[].nome' dados.json
```

E lembre da regra de quem vai manter isso depois: se o padrão tem mais de uma linha, escreva um comentário explicando o que ele encontra, com um exemplo.
