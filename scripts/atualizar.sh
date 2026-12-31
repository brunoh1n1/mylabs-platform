#!/usr/bin/env bash
# Baixa a versão mais recente e reinicia só o que mudou. Feito para rodar por um timer.
set -euo pipefail
cd "$(dirname "$0")/.."

docker compose pull --quiet
docker compose up -d --wait --remove-orphans --quiet-pull
docker image prune -f >/dev/null
scripts/baixar_videos.sh
