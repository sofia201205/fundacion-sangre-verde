#!/bin/bash
set -e

if [ -z "$1" ]; then
  echo "Uso: ./scripts/restore_db.sh ./backups/<carpeta_respaldo> [bd_destino_opcional]"
  exit 1
fi

CARPETA_RESPALDO="$1"
BD_DESTINO="$2"
DUMP_FILE=$(find "${CARPETA_RESPALDO}" -maxdepth 1 -name "*.dump" | head -n 1)
TAR_FILE=$(find "${CARPETA_RESPALDO}" -maxdepth 1 -name "*.tar.gz" | head -n 1)

if [ -z "${DUMP_FILE}" ]; then
  echo "Error: No se encontró archivo .dump en ${CARPETA_RESPALDO}"
  exit 1
fi

echo "================================================================="
echo " ADVERTENCIA DE SEGURIDAD: RESTAURACIÓN CON --clean"
echo "================================================================="
echo "Esta acción sobrescribirá los datos existentes usando --clean."
echo "Origen: ${CARPETA_RESPALDO}"
[ -n "${BD_DESTINO}" ] && echo "Base de datos destino (aislada): ${BD_DESTINO}"
read -p "Escriba CONFIRMAR para continuar: " CONFIRM
if [ "${CONFIRM}" != "CONFIRMAR" ]; then
  echo "Restauración cancelada."
  exit 0
fi

echo "[1/4] Deteniendo servicio web..."
docker compose stop web || true

echo "[2/4] Generando respaldo preventivo previo a la restauración..."
PREV_DIR="backups/preventivo_$(date +%Y%m%d_%H%M%S)"
mkdir -p "${PREV_DIR}"
docker compose exec -T db sh -c "pg_dump -U \$POSTGRES_USER -d \${BD_DESTINO:-\$POSTGRES_DB} -F c -f /tmp/prev_fsv.dump" || true
docker compose cp "db:/tmp/prev_fsv.dump" "${PREV_DIR}/prev_fsv.dump" 2>/dev/null || true
docker compose exec -T db rm -f /tmp/prev_fsv.dump || true
[ -d "media" ] && cp -r media "${PREV_DIR}/"
[ -d "documentos_privados" ] && cp -r documentos_privados "${PREV_DIR}/"
echo "Respaldo preventivo guardado en ${PREV_DIR}"

echo "[3/4] Restaurando base de datos con --exit-on-error y --single-transaction..."
docker compose cp "${DUMP_FILE}" db:/tmp/restore_fsv.dump
if [ -n "${BD_DESTINO}" ]; then
  docker compose exec -T db sh -c "pg_restore -U \$POSTGRES_USER -d '${BD_DESTINO}' --clean --if-exists --no-owner --exit-on-error --single-transaction /tmp/restore_fsv.dump"
else
  docker compose exec -T db sh -c "pg_restore -U \$POSTGRES_USER -d \$POSTGRES_DB --clean --if-exists --no-owner --exit-on-error --single-transaction /tmp/restore_fsv.dump"
fi
docker compose exec -T db rm -f /tmp/restore_fsv.dump

echo "[4/4] Restaurando carpetas media/ y documentos_privados/..."
if [ -n "${TAR_FILE}" ]; then
  rm -rf media documentos_privados
  tar -xzf "${TAR_FILE}" -C .
fi

echo "Iniciando servicio web nuevamente..."
docker compose start web || true
echo "Restauración completada exitosamente (código de salida 0)."
