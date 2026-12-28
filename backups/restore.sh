#!/usr/bin/env bash

set -euo pipefail
if [ $# -lt 1 ]; then
  echo "Chose file: ./backups/restore.sh backup_….sql.Last backups:" >&2
  ls -t "$(dirname "$0")"/backup_*.sql 2>/dev/null | head -5 >&2
  exit 1
fi
file=$(basename "$1")
docker exec postgres_container sh -c \
  'psql -v ON_ERROR_STOP=1 -q -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f "/backups/$1"' sh "$file" > /dev/null
echo "Restore from backups/$file"