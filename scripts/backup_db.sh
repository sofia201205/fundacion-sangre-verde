#!/usr/bin/env bash
set -euo pipefail

FECHA=$(date +%Y%m%d_%H%M%S)
CARPETA="backups/respaldo_fsv_${FECHA}"
ARCHIVO_DB="respaldo_fsv_${FECHA}.dump"
ARCHIVO_MEDIA="archivos_fsv_${FECHA}.tar.gz"
RESPALDO_OK=false

mkdir -p "${CARPETA}"

# Punto 4: Limpieza automática ante cualquier fallo o interrupción
cleanup_on_exit() {
  local exit_code=$?
  docker compose exec -T db rm -f "/tmp/${ARCHIVO_DB}" >/dev/null 2>&1 || true
  if [ $exit_code -ne 0 ] || [ "${RESPALDO_OK}" != true ]; then
    echo "Error o interrupción detectada durante el respaldo. Eliminando carpeta incompleta ${CARPETA}..." >&2
    rm -rf "${CARPETA}"
  fi
}
trap cleanup_on_exit EXIT

echo "[1/3] Generando y validando respaldo de PostgreSQL..."
docker compose exec -T db sh -c "pg_dump -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" -F c -f \"/tmp/${ARCHIVO_DB}\""

# Validar integridad interna del .dump antes de copiarlo
docker compose exec -T db sh -c "pg_restore --list \"/tmp/${ARCHIVO_DB}\" > /dev/null"

docker compose cp "db:/tmp/${ARCHIVO_DB}" "${CARPETA}/${ARCHIVO_DB}"
docker compose exec -T db rm -f "/tmp/${ARCHIVO_DB}"

if [ ! -s "${CARPETA}/${ARCHIVO_DB}" ]; then
  echo "Error: El archivo ${ARCHIVO_DB} copiado está vacío." >&2
  exit 1
fi

echo "[2/3] Respaldando y verificando estructura de media/ y documentos_privados/..."
CARPETAS=()
[ -d "media" ] && CARPETAS+=("media")
[ -d "documentos_privados" ] && CARPETAS+=("documentos_privados")

if [ ${#CARPETAS[@]} -gt 0 ]; then
  tar -czf "${CARPETA}/${ARCHIVO_MEDIA}" "${CARPETAS[@]}"
  
  LISTA_ARCHIVOS=$(tar -tzf "${CARPETA}/${ARCHIVO_MEDIA}")
  for dir in "${CARPETAS[@]}"; do
    if ! echo "${LISTA_ARCHIVOS}" | grep -q "^${dir}/"; then
      echo "Error: El archivo comprimido no contiene la estructura de carpeta esperada '${dir}/'." >&2
      exit 1
    fi
  done

  echo "Archivos multimedia y privados respaldados y verificados en ${CARPETA}/${ARCHIVO_MEDIA}"
else
  echo "Aviso: No se encontraron directorios media/ o documentos_privados/."
fi

echo "[3/3] Generando y comprobando sumas de verificación SHA-256..."
(
  cd "${CARPETA}"
  sha256sum "${ARCHIVO_DB}" > "${ARCHIVO_DB}.sha256"
  sha256sum -c "${ARCHIVO_DB}.sha256"

  if [ -f "${ARCHIVO_MEDIA}" ]; then
    sha256sum "${ARCHIVO_MEDIA}" > "${ARCHIVO_MEDIA}.sha256"
    sha256sum -c "${ARCHIVO_MEDIA}.sha256"
  fi
)

RESPALDO_OK=true
echo "Respaldo completo y verificado creado exitosamente en ./${CARPETA}"
