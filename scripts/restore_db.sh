#!/usr/bin/env bash
set -euo pipefail

CARPETA_RESPALDO="${1:?Uso: $0 <carpeta_respaldo> [bd_alternativa]}"
BD_ALTERNATIVA="${2:-}"

if [ ! -d "${CARPETA_RESPALDO}" ]; then
  echo "Error: No existe la carpeta de respaldo ${CARPETA_RESPALDO}" >&2
  exit 1
fi

DUMP_FILE=$(find "${CARPETA_RESPALDO}" -maxdepth 1 -name "*.dump" | head -n 1)
MEDIA_FILE=$(find "${CARPETA_RESPALDO}" -maxdepth 1 -name "*.tar.gz" | head -n 1)

if [ -z "${DUMP_FILE}" ]; then
  echo "Error: No se encontró archivo .dump en ${CARPETA_RESPALDO}" >&2
  exit 1
fi

DUMP_NAME=$(basename "${DUMP_FILE}")

# 1. VERIFICACIÓN DE INTEGRIDAD (SHA-256)
echo "[1/5] Verificando integridad de los respaldos..."
if [ ! -f "${DUMP_FILE}.sha256" ]; then
  echo "Error: Falta archivo de integridad ${DUMP_FILE}.sha256" >&2
  exit 1
fi
(cd "${CARPETA_RESPALDO}" && sha256sum -c "${DUMP_NAME}.sha256")

if [ -n "${MEDIA_FILE}" ]; then
  MEDIA_NAME=$(basename "${MEDIA_FILE}")
  if [ ! -f "${MEDIA_FILE}.sha256" ]; then
    echo "Error: Falta archivo de integridad ${MEDIA_FILE}.sha256" >&2
    exit 1
  fi
  (cd "${CARPETA_RESPALDO}" && sha256sum -c "${MEDIA_NAME}.sha256")
fi

# 2. EXTRAER Y VALIDAR EN CARPETA TEMPORAL ANTES DE BORRAR NADA
echo "[2/5] Extrayendo y validando archivos en carpeta temporal..."
TMP_DIR=$(mktemp -d)
cleanup() {
  rm -rf "${TMP_DIR}"
  docker compose exec -T db rm -f "/tmp/${DUMP_NAME}" >/dev/null 2>&1 || true
}
trap cleanup EXIT

if [ -n "${MEDIA_FILE}" ]; then
  tar -tzf "${MEDIA_FILE}" > /dev/null
  tar -xzf "${MEDIA_FILE}" -C "${TMP_DIR}"

  ARCHIVOS_EXTRAIDOS=$(find "${TMP_DIR}" -type f | wc -l)
  if [ "${ARCHIVOS_EXTRAIDOS}" -eq 0 ]; then
    echo "Error: El archivo comprimido está vacío; se cancela la operación." >&2
    exit 1
  fi
fi

docker compose cp "${DUMP_FILE}" "db:/tmp/${DUMP_NAME}"
docker compose exec -T db sh -c "pg_restore --list \"/tmp/${DUMP_NAME}\" > /dev/null"

# 3. EVIDENCIA ANTES DE LA RESTAURACIÓN
echo "[3/5] Registrando evidencia ANTES de la restauración..."
CONTEO_ANTES=$(find media documentos_privados -type f 2>/dev/null | wc -l | tr -d ' ')
echo " -> Archivos actuales en entorno principal: ${CONTEO_ANTES}"
find media documentos_privados -type f 2>/dev/null | sort

# 4. RESTAURACIÓN (AISLADA EN BD ALTERNATIVA vs ENTORNO PRINCIPAL)
if [ -n "${BD_ALTERNATIVA}" ]; then
  echo "[4/5] Ejecutando restauración aislada en BD alternativa: ${BD_ALTERNATIVA}..."
  docker compose exec -T db sh -c "psql -U \"\$POSTGRES_USER\" -d postgres -c 'DROP DATABASE IF EXISTS \"${BD_ALTERNATIVA}\";'"
  docker compose exec -T db sh -c "psql -U \"\$POSTGRES_USER\" -d postgres -c 'CREATE DATABASE \"${BD_ALTERNATIVA}\";'"
  docker compose exec -T db sh -c "pg_restore -U \"\$POSTGRES_USER\" -d \"${BD_ALTERNATIVA}\" --clean --if-exists --no-owner \"/tmp/${DUMP_NAME}\""

  CARPETA_PRUEBA="backups/prueba_aislada_$(date +%Y%m%d_%H%M%S)"
  mkdir -p "${CARPETA_PRUEBA}"
  [ -d "${TMP_DIR}/media" ] && cp -r "${TMP_DIR}/media" "${CARPETA_PRUEBA}/"
  [ -d "${TMP_DIR}/documentos_privados" ] && cp -r "${TMP_DIR}/documentos_privados" "${CARPETA_PRUEBA}/"

  echo "[5/5] Evidencia DESPUÉS (entorno aislado):"
  CONTEO_AISLADO=$(find "${CARPETA_PRUEBA}" -type f | wc -l | tr -d ' ')
  echo " -> Archivos recuperados en ${CARPETA_PRUEBA}: ${CONTEO_AISLADO}"
  find "${CARPETA_PRUEBA}" -type f | sort
  echo "Restauración en BD alternativa completada sin alterar el entorno principal."
else
  echo "[4/5] Generando respaldo preventivo obligatorio antes de sobrescribir..."
  FECHA_PREV=$(date +%Y%m%d_%H%M%S)
  CARPETA_PREV="backups/preventivo_pre_restore_${FECHA_PREV}"
  mkdir -p "${CARPETA_PREV}"

  docker compose exec -T db sh -c "pg_dump -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" -F c -f \"/tmp/prev_${FECHA_PREV}.dump\""
  docker compose cp "db:/tmp/prev_${FECHA_PREV}.dump" "${CARPETA_PREV}/prev_${FECHA_PREV}.dump"
  docker compose exec -T db rm -f "/tmp/prev_${FECHA_PREV}.dump"

  CARPETAS_PREV=()
  [ -d "media" ] && CARPETAS_PREV+=("media")
  [ -d "documentos_privados" ] && CARPETAS_PREV+=("documentos_privados")
  if [ ${#CARPETAS_PREV[@]} -gt 0 ]; then
    tar -czf "${CARPETA_PREV}/prev_archivos_${FECHA_PREV}.tar.gz" "${CARPETAS_PREV[@]}"
  fi

  # Reemplazar archivos locales solo tras validar extracción y respaldo preventivo
  if [ -n "${MEDIA_FILE}" ]; then
    [ -d "media" ] && rm -rf media/*
    [ -d "documentos_privados" ] && rm -rf documentos_privados/*

    if [ -d "${TMP_DIR}/media" ]; then
      mkdir -p media
      cp -r "${TMP_DIR}/media/." media/
    fi
    if [ -d "${TMP_DIR}/documentos_privados" ]; then
      mkdir -p documentos_privados
      cp -r "${TMP_DIR}/documentos_privados/." documentos_privados/
    fi
  fi

  # Restaurar base de datos principal
  docker compose exec -T db sh -c "pg_restore -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" --clean --if-exists --no-owner \"/tmp/${DUMP_NAME}\""

  # 5. EVIDENCIA DESPUÉS Y REINICIO CONDICIONADO
  echo "[5/5] Registrando evidencia DESPUÉS de la restauración..."
  CONTEO_DESPUES=$(find media documentos_privados -type f 2>/dev/null | wc -l | tr -d ' ')
  echo " -> Archivos recuperados en entorno principal: ${CONTEO_DESPUES}"
  find media documentos_privados -type f 2>/dev/null | sort

  echo "Reiniciando servicio web tras restauración íntegra..."
  docker compose restart web
  echo "Restauración completada y plataforma reiniciada correctamente."
fi

