#!/bin/bash
set -e
mkdir -p backups
FECHA=$(date +%Y%m%d_%H%M%S)
ARCHIVO="respaldo_fsv_${FECHA}.dump"

docker compose exec -T db sh -c "pg_dump -U \$POSTGRES_USER -d \$POSTGRES_DB -F c -f /tmp/${ARCHIVO}"
docker compose cp "db:/tmp/${ARCHIVO}" "./backups/${ARCHIVO}"
echo "Respaldo creado exitosamente en ./backups/${ARCHIVO}"
