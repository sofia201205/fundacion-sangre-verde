#!/bin/bash
set -e

FECHA=$(date +%Y%m%d_%H%M%S)
CARPETA="backups/respaldo_fsv_${FECHA}"
ARCHIVO_DB="respaldo_fsv_${FECHA}.dump"
ARCHIVO_MEDIA="archivos_fsv_${FECHA}.tar.gz"

mkdir -p "${CARPETA}"

echo "[1/2] Generando respaldo de PostgreSQL..."
docker compose exec -T db sh -c "pg_dump -U \$POSTGRES_USER -d \$POSTGRES_DB -F c -f /tmp/${ARCHIVO_DB}"
docker compose cp "db:/tmp/${ARCHIVO_DB}" "${CARPETA}/${ARCHIVO_DB}"
docker compose exec -T db rm -f "/tmp/${ARCHIVO_DB}"

echo "[2/2] Respaldando carpetas media/ y documentos_privados/..."
CARPETAS=""
[ -d "media" ] && CARPETAS="${CARPETAS} media"
[ -d "documentos_privados" ] && CARPETAS="${CARPETAS} documentos_privados"

if [ -n "${CARPETAS}" ]; then
  tar -czf "${CARPETA}/${ARCHIVO_MEDIA}" ${CARPETAS}
  echo "Archivos multimedia y privados respaldados en ${CARPETA}/${ARCHIVO_MEDIA}"
else
  echo "Aviso: No se encontraron directorios media/ o documentos_privados/."
fi

echo "Respaldo completo creado exitosamente en ./${CARPETA}"
