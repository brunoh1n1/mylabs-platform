#!/usr/bin/env bash
# Traz da release "videos" só o que falta ou mudou, conferindo o hash de cada arquivo.
set -euo pipefail
cd "$(dirname "$0")/.."
origem=${VIDEOS_ORIGEM:-https://github.com/brunoh1n1/mylabs-platform/releases/download/videos}
mkdir -p videos

docker compose exec -T api python -c '
import json, pathlib
resumo = pathlib.Path("/conteudo/videos.json")
for chave, v in (json.loads(resumo.read_text()) if resumo.is_file() else {}).items():
    for ext, soma in v["arquivos"].items():
        print(soma, chave + "." + ext)
' | while read -r soma arquivo; do
  [[ $arquivo =~ ^[a-z0-9-]+/[a-z0-9-]+\.(mp4|jpg|vtt)$ ]] || continue
  if [ -f "videos/$arquivo" ] && [ "$(sha256sum < "videos/$arquivo" | cut -d' ' -f1)" = "$soma" ]; then continue; fi
  mkdir -p "videos/${arquivo%/*}"
  parcial="videos/$arquivo.parcial"
  if curl -fsSL --retry 3 "$origem/${arquivo/\//__}" -o "$parcial" && echo "$soma  $parcial" | sha256sum -c --quiet; then
    chmod 644 "$parcial" && mv "$parcial" "videos/$arquivo"
  else
    echo "não consegui baixar $arquivo" >&2; rm -f "$parcial"
  fi
done
