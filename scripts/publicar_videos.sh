#!/usr/bin/env bash
# Envia para a release "videos" o que ainda não está lá na versão atual. Precisa do gh autenticado.
set -euo pipefail
cd "$(dirname "$0")/.."
gh release view videos >/dev/null 2>&1 || gh release create videos --latest=false -t "Vídeos dos cursos" \
  -n "Arquivos gerados por midia/gerar.py. A plataforma baixa daqui, conferindo o hash."
gh release view videos --json assets --jq '.assets[] | "\(.digest) \(.name)"' > /tmp/enviados.$$
trap 'rm -rf /tmp/enviados.$$ /tmp/envio.$$' EXIT
mkdir /tmp/envio.$$
python3 -c '
import json
for chave, v in json.load(open("conteudo/videos.json")).items():
    for ext, soma in v["arquivos"].items():
        print(soma, chave + "." + ext)
' | while read -r soma arquivo; do
  nome=${arquivo/\//__}
  grep -q "^sha256:$soma $nome$" /tmp/enviados.$$ || cp "videos/$arquivo" "/tmp/envio.$$/$nome"
done
ls /tmp/envio.$$ | wc -l
find /tmp/envio.$$ -type f -print0 | xargs -0 -r -n 12 gh release upload videos --clobber
