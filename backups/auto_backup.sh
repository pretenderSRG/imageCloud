#!/bin/sh

INTERVAL="${INTERVAL:-3600}"
KEEP="${KEEP:-24}"
export PGPASSWORD="$POSTGRES_PASSWORD"

while true; do
    sleep "$INTERVAL"
    f="/backups/backup_$(date +%Y-%m-%d_%H%M%S).sql"
    if pg_dump --clean --if-exists -h postgres -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f "$f"; then
        echo "OK: $f"
    else
        echo "FAIL: pg_dump" && rm -f "$f"
    fi
    ls -1t /backups/backup_*.sql | tail -n +$((KEEP + 1)) | xargs -r rm --
done