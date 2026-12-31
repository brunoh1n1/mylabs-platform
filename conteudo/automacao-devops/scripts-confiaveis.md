Um script de automação roda sem ninguém olhando. O pior resultado não é falhar: é **falhar no meio e continuar**.

## Pare no primeiro erro

```bash
#!/usr/bin/env bash
set -euo pipefail
```

- `-e` encerra quando um comando falha.
- `-u` trata variável não definida como erro. Sem isso, `rm -rf "$PASTA/"` com `PASTA` vazia vira `rm -rf /`.
- `-o pipefail` faz `a | b` falhar se `a` falhar, e não só se `b` falhar.

## Código de saída é o contrato

Todo comando termina com um número: `0` é sucesso e qualquer outro é falha. Pipelines, agendadores e o Kubernetes decidem o próximo passo por ele. Ao recusar uma entrada, avise em *stderr* e saia com erro:

```bash
[ -d "$1" ] || { echo "pasta não existe: $1" >&2; exit 1; }
```

## Seja idempotente

Rodar duas vezes deve dar o mesmo resultado que rodar uma. Prefira `mkdir -p` a `mkdir`, e `ln -sfn` a `ln -s`.

## Troque de versão num passo só

Copiar arquivos por cima da versão no ar deixa o sistema, por alguns segundos, com metade de cada uma. A saída clássica é ter uma pasta por versão e um link que aponta para a atual:

```text
app/
  versoes/1.0/
  versoes/1.1/
  atual -> versoes/1.1
```

Publicar é trocar o link. Voltar atrás também. No próximo lab, você escreve esse script.
