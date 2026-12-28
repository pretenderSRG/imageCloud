#!/usr/bin/env bash

set -euo pipefail
docker exec postgres_container sh -c \
  'f=/backups/backup_$(date +%Y-%m-%d_%H%M%S).sql && pg_dump --clean --if-exists -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f "$f" && echo "Saved: $f"'