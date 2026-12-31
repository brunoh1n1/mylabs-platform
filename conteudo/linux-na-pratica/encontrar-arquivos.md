"Onde está aquele arquivo?" e "o que está enchendo este disco?" são perguntas diárias. O `find` responde às duas, e ainda age sobre o que encontra.

## A estrutura

```bash
find ONDE CONDIÇÕES AÇÃO
```

Ele desce por todas as pastas a partir de ONDE, testa cada item e executa a ação nos que passam. Sem ação, apenas mostra o caminho.

```bash
find /etc -type f -name '*.conf'
```

As aspas em `'*.conf'` são obrigatórias na prática. Sem elas, o shell troca o curinga pelos nomes da pasta atual **antes** de chamar o `find`, e a busca sai errada de um jeito difícil de perceber.

## As condições que importam

| Condição | Significado |
|---|---|
| `-type f` / `-type d` | arquivo ou pasta |
| `-iname '*.jpg'` | nome, sem diferenciar maiúsculas |
| `-size +100M` | maior que 100 MB |
| `-mtime -1` | alterado nas últimas 24 horas |
| `-mtime +30` | alterado há mais de 30 dias |
| `-newer ref.txt` | mais novo que o arquivo de referência |
| `-user ana` | pertence a Ana |
| `-empty` | vazio |

Várias condições seguidas significam "e". Para "ou", use `-o` com parênteses protegidos:

```bash
find . -type f \( -name '*.tmp' -o -name '*.bak' \)
```

## O que mudou aqui?

Em um incidente, uma das melhores perguntas é o que foi alterado há pouco:

```bash
find /etc -type f -mmin -60
```

Isso lista as configurações alteradas na última hora. Muitas vezes, a causa do problema é a primeira linha.

## Agir sobre os resultados

```bash
find logs -name '*.log' -mtime +30 -delete
find site -type f -exec chmod 644 {} +
```

O `{}` é trocado pelos arquivos encontrados. O `+` no fim junta muitos nomes em uma única chamada, o que é muito mais rápido que `\;`, que chama o programa uma vez por arquivo.

**A ordem importa.** O `find` avalia da esquerda para a direita. Em `find logs -delete -name '*.log'`, o `-delete` vem primeiro e apaga **tudo**. Coloque a ação sempre no fim, e rode antes sem ela.

## Nomes com espaço

Combinar `find` com `xargs` quebra quando há espaços nos nomes. O par `-print0` e `-0` usa um separador que não pode existir em nomes de arquivo:

```bash
find . -name '*.txt' -print0 | xargs -0 wc -l
```

## O que está enchendo o disco?

```bash
du -h --max-depth=1 /var | sort -h
find /var -type f -size +50M -exec ls -lh {} +
```

O primeiro mostra o tamanho de cada pasta, da menor para a maior. O segundo lista os arquivos grandes. Vá descendo pela pasta mais pesada até achar o culpado.

## E o locate, o which?

- `which programa` mostra qual executável roda quando você digita aquele nome.
- `locate nome` busca em um índice pronto. É instantâneo, mas pode estar desatualizado, porque o índice costuma ser refeito uma vez por dia.

Para uma decisão importante, prefira o `find`: ele olha o disco como está agora.
