#!/usr/bin/env bash
# Copia o banco com a plataforma no ar e guarda as últimas 14 cópias. Uso: backup.sh [pasta]
set -euo pipefail
cd "$(dirname "$0")/.."
pasta=${1:-backups}
umask 077
mkdir -p "$pasta"
destino="$pasta/mylabs-$(date +%Y%m%d-%H%M%S).db"

docker compose exec -T api python -c '
import sqlite3, sys
origem = sqlite3.connect("/dados/mylabs.db")
copia = sqlite3.connect("/tmp/copia.db")
origem.backup(copia)
copia.close()
sys.stdout.buffer.write(open("/tmp/copia.db", "rb").read())
' > "$destino.parcial"
mv "$destino.parcial" "$destino"
find "$pasta" -name 'mylabs-*.db' | sort | head -n -14 | xargs -r rm --
echo "$destino"
