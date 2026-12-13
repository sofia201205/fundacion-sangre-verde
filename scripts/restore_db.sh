#!/bin/bash
set -e
if [ -z "$1" ]; then
  echo "Uso: ./scripts/restore_db.sh ./backups/<archivo.dump>"
  exit 1
fi

docker compose cp "$1" db:/tmp/restore_fsv.dump
docker compose exec -T db sh -c "pg_restore -U \$POSTGRES_USER -d \$POSTGRES_DB --clean --if-exists /tmp/restore_fsv.dump"
echo "Base de datos restaurada correctamente desde $1"
