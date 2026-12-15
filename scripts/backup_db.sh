#!/usr/bin/env bash
set -euo pipefail

FECHA=$(date +%Y%m%d_%H%M%S)
CARPETA="backups/respaldo_fsv_${FECHA}"
ARCHIVO_DB="respaldo_fsv_${FECHA}.dump"
ARCHIVO_MEDIA="archivos_fsv_${FECHA}.tar.gz"

mkdir -p "${CARPETA}"

echo "[1/3] Generando respaldo de PostgreSQL..."
docker compose exec -T db sh -c "pg_dump -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" -F c -f \"/tmp/${ARCHIVO_DB}\""

# Validar integridad interna del .dump antes de copiarlo
docker compose exec -T db sh -c "pg_restore --list \"/tmp/${ARCHIVO_DB}\" > /dev/null"

docker compose cp "db:/tmp/${ARCHIVO_DB}" "${CARPETA}/${ARCHIVO_DB}"
docker compose exec -T db rm -f "/tmp/${ARCHIVO_DB}"

echo "[2/3] Respaldando carpetas media/ y documentos_privados/..."
CARPETAS=()
[ -d "media" ] && CARPETAS+=("media")
[ -d "documentos_privados" ] && CARPETAS+=("documentos_privados")

if [ ${#CARPETAS[@]} -gt 0 ]; then
  tar -czf "${CARPETA}/${ARCHIVO_MEDIA}" "${CARPETAS[@]}"
  tar -tzf "${CARPETA}/${ARCHIVO_MEDIA}" > /dev/null
  echo "Archivos multimedia y privados respaldados en ${CARPETA}/${ARCHIVO_MEDIA}"
else
  echo "Aviso: No se encontraron directorios media/ o documentos_privados/."
fi

echo "[3/3] Generando sumas de verificación SHA-256..."
(
  cd "${CARPETA}"
  sha256sum "${ARCHIVO_DB}" > "${ARCHIVO_DB}.sha256"
  if [ -f "${ARCHIVO_MEDIA}" ]; then
    sha256sum "${ARCHIVO_MEDIA}" > "${ARCHIVO_MEDIA}.sha256"
  fi
)

echo "Respaldo completo y verificado creado exitosamente en ./${CARPETA}"


