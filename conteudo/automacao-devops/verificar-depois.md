"A publicação terminou com sucesso" significa apenas que os arquivos foram copiados. A pergunta que interessa é outra: **o sistema está funcionando para as pessoas?**

## Teste de fumaça

O nome vem da eletrônica: ligue o aparelho e veja se sai fumaça. São poucas conferências, rápidas, no ambiente de verdade:

```bash
#!/usr/bin/env bash
set -euo pipefail
base=${1:?informe o endereço}

curl -fsS --max-time 5 "$base/saude" > /dev/null
versao=$(curl -fsS --max-time 5 "$base/versao")
[ "$versao" = "$2" ] || { echo "versão no ar: $versao" >&2; exit 1; }
curl -fsS --max-time 5 "$base/produtos" | jq -e 'length > 0' > /dev/null
```

A segunda conferência é a mais esquecida. Não são raros os casos em que a publicação "deu certo" e a versão antiga continua no ar, por causa de um cache ou de um contêiner que não foi trocado.

## Espere ficar pronto, sem tempo fixo

```bash
esperar() {
  for _ in $(seq 30); do
    curl -fsS --max-time 2 "$1/saude" > /dev/null 2>&1 && return 0
    sleep 1
  done
  return 1
}
```

Um `sleep 20` é curto demais nos dias ruins e longo demais em todos os outros.

## O que observar depois

Alguns defeitos não aparecem no primeiro minuto. Acompanhe por um tempo proporcional ao risco:

- **Taxa de erro**, comparada com a de antes.
- **Tempo de resposta**, olhando os mais lentos, e não a média.
- **Volume**: uma queda brusca no número de pedidos também é defeito.
- **Uma medida do negócio**: compras, cadastros, logins.

A última pega o que as outras não veem. O site pode responder 200 em 50 ms, com o botão de comprar escondido por um erro de layout.

Marque o momento da publicação nos gráficos. A pergunta "isso começou junto com a versão nova?" passa a ser respondida com um olhar.

## Volta automática

Juntando as peças:

```bash
anterior=$(versao_no_ar)
publicar "$nova"
if ! esperar "$base" || ! ./fumaca.sh "$base" "$nova"; then
  publicar "$anterior"
  echo "a versão $nova falhou, $anterior restaurada" >&2
  exit 1
fi
```

Três cuidados:

1. O script deve sair com **erro** depois de voltar. A volta funcionou, mas a publicação falhou, e a equipe precisa saber.
2. Confira também a versão restaurada. Voltar para algo quebrado é pior.
3. Não tente de novo sozinho. Se falhou por um defeito, vai falhar outra vez.

## Registre

Quem publicou, qual versão, quando e o resultado. Basta uma linha em um arquivo ou uma mensagem no canal da equipe. No próximo incidente, a primeira pergunta será "o que mudou?", e a resposta estará pronta.
