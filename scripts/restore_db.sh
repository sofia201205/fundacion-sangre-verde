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
WEB_DETENIDO=false
MANTENER_WEB_DETENIDO=false
TMP_DIR=$(mktemp -d)

cleanup() {
  rm -rf "${TMP_DIR}"
  docker compose exec -T db rm -f "/tmp/${DUMP_NAME}" >/dev/null 2>&1 || true
  if [ "${WEB_DETENIDO}" = true ] && [ "${MANTENER_WEB_DETENIDO}" = false ]; then
    docker compose start web >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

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

# 2. EXTRAER Y VALIDAR ESTRUCTURA EN CARPETA TEMPORAL ANTES DE BORRAR NADA
echo "[2/5] Extrayendo y validando estructura en carpeta temporal..."
if [ -n "${MEDIA_FILE}" ]; then
  tar -tzf "${MEDIA_FILE}" > /dev/null
  tar -xzf "${MEDIA_FILE}" -C "${TMP_DIR}"

  if [ ! -d "${TMP_DIR}/media" ] && [ ! -d "${TMP_DIR}/documentos_privados" ]; then
    echo "Error: Estructura inválida en ${MEDIA_FILE}. Faltan directorios 'media' o 'documentos_privados'." >&2
    exit 1
  fi

  ARCHIVOS_EXTRAIDOS=$(find "${TMP_DIR}/media" "${TMP_DIR}/documentos_privados" -type f 2>/dev/null | wc -l | tr -d ' ')
  if [ "${ARCHIVOS_EXTRAIDOS}" -eq 0 ]; then
    echo "Error: Los directorios de documentos en el respaldo están vacíos; se cancela la operación." >&2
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
  if [[ ! "${BD_ALTERNATIVA}" =~ ^[a-zA-Z0-9_]+$ ]]; then
    echo "Error: Nombre de base alternativa inválido. Use solo letras, números y guiones bajos." >&2
    exit 1
  fi

  BD_PRINCIPAL=$(docker compose exec -T db sh -c 'printf "%s" "$POSTGRES_DB"' | tr -d '\r')
  if [ "${BD_ALTERNATIVA}" = "${BD_PRINCIPAL}" ] || [ "${BD_ALTERNATIVA}" = "postgres" ] || [ "${BD_ALTERNATIVA}" = "template0" ] || [ "${BD_ALTERNATIVA}" = "template1" ]; then
    echo "Error: La base alternativa ('${BD_ALTERNATIVA}') no puede coincidir con la base principal ('${BD_PRINCIPAL}') ni con bases del sistema." >&2
    exit 1
  fi

  DB_EXISTE=$(docker compose exec -T db sh -c "psql -U \"\$POSTGRES_USER\" -d postgres -tAc \"SELECT 1 FROM pg_database WHERE datname='${BD_ALTERNATIVA}'\"" | tr -d '[:space:]')
  if [ "${DB_EXISTE}" = "1" ]; then
    echo "ADVERTENCIA: La base de datos alternativa '${BD_ALTERNATIVA}' ya existe y será eliminada."
    read -r -p "Escriba CONFIRMAR para eliminarla y continuar: " CONF_ALT
    if [ "${CONF_ALT}" != "CONFIRMAR" ]; then
      echo "Operación cancelada por el usuario." >&2
      exit 1
    fi
    docker compose exec -T db sh -c "psql -U \"\$POSTGRES_USER\" -d postgres -c 'DROP DATABASE \"${BD_ALTERNATIVA}\";'"
  fi

  echo "[4/5] Ejecutando restauración aislada en BD alternativa: ${BD_ALTERNATIVA}..."
  docker compose exec -T db sh -c "psql -U \"\$POSTGRES_USER\" -d postgres -c 'CREATE DATABASE \"${BD_ALTERNATIVA}\";'"
  docker compose exec -T db sh -c "pg_restore -U \"\$POSTGRES_USER\" -d \"${BD_ALTERNATIVA}\" --exit-on-error --single-transaction --no-owner \"/tmp/${DUMP_NAME}\""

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
  echo "=================================================================="
  echo "ADVERTENCIA CRÍTICA: Está a punto de sobrescribir la base de datos"
  echo "principal y los documentos actuales de Fundación Sangre Verde."
  echo "=================================================================="
  read -r -p "Escriba exactamente CONFIRMAR para continuar: " CONFIRMACION
  if [ "${CONFIRMACION}" != "CONFIRMAR" ]; then
    echo "Restauración cancelada por el usuario." >&2
    exit 1
  fi

  echo "[4/5] Deteniendo servicio web antes de intervenir el entorno principal..."
  docker compose stop web
  WEB_DETENIDO=true

  echo "Generando y verificando respaldo preventivo obligatorio..."
  FECHA_PREV=$(date +%Y%m%d_%H%M%S)
  CARPETA_PREV="backups/preventivo_pre_restore_${FECHA_PREV}"
  mkdir -p "${CARPETA_PREV}"

  PREV_DUMP_NAME="prev_${FECHA_PREV}.dump"
  docker compose exec -T db sh -c "pg_dump -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" -F c -f \"/tmp/${PREV_DUMP_NAME}\""
  docker compose cp "db:/tmp/${PREV_DUMP_NAME}" "${CARPETA_PREV}/${PREV_DUMP_NAME}"
  docker compose exec -T db rm -f "/tmp/${PREV_DUMP_NAME}"

  (cd "${CARPETA_PREV}" && sha256sum "${PREV_DUMP_NAME}" > "${PREV_DUMP_NAME}.sha256" && sha256sum -c "${PREV_DUMP_NAME}.sha256")
  docker compose cp "${CARPETA_PREV}/${PREV_DUMP_NAME}" "db:/tmp/${PREV_DUMP_NAME}"
  docker compose exec -T db sh -c "pg_restore --list \"/tmp/${PREV_DUMP_NAME}\" > /dev/null"
  docker compose exec -T db rm -f "/tmp/${PREV_DUMP_NAME}"

  CARPETAS_PREV=()
  [ -d "media" ] && CARPETAS_PREV+=("media")
  [ -d "documentos_privados" ] && CARPETAS_PREV+=("documentos_privados")

  if [ ${#CARPETAS_PREV[@]} -gt 0 ]; then
    PREV_TAR_NAME="prev_archivos_${FECHA_PREV}.tar.gz"
    tar -czf "${CARPETA_PREV}/${PREV_TAR_NAME}" "${CARPETAS_PREV[@]}"
    (cd "${CARPETA_PREV}" && sha256sum "${PREV_TAR_NAME}" > "${PREV_TAR_NAME}.sha256" && sha256sum -c "${PREV_TAR_NAME}.sha256")

    LISTA_PREV=$(tar -tzf "${CARPETA_PREV}/${PREV_TAR_NAME}")
    for carpeta in "${CARPETAS_PREV[@]}"; do
      if ! echo "${LISTA_PREV}" | grep -q "^${carpeta}/"; then
        echo "Error: El respaldo preventivo no contiene la estructura de carpeta '${carpeta}/'." >&2
        exit 1
      fi
    done
  fi

  ROLLBACK_DOCS="${TMP_DIR}/rollback_docs"
  mkdir -p "${ROLLBACK_DOCS}"
  BD_MODIFICADA=false
  DOCS_MODIFICADOS=false

  rollback_principal() {
    echo "ERROR DETECTADO: Ejecutando recuperación ante fallos (rollback)..." >&2
    local rollback_ok=true

    if [ "${DOCS_MODIFICADOS}" = true ]; then
      if [ -d "${TMP_DIR}/media" ]; then
        rm -rf media
        [ -d "${ROLLBACK_DOCS}/media" ] && mv "${ROLLBACK_DOCS}/media" ./
      fi
      if [ -d "${TMP_DIR}/documentos_privados" ]; then
        rm -rf documentos_privados
        [ -d "${ROLLBACK_DOCS}/documentos_privados" ] && mv "${ROLLBACK_DOCS}/documentos_privados" ./
      fi
      echo " -> Documentos restaurados a su estado previo." >&2
    fi

    if [ "${BD_MODIFICADA}" = true ]; then
      if docker compose cp "${CARPETA_PREV}/${PREV_DUMP_NAME}" "db:/tmp/${PREV_DUMP_NAME}" && \
         docker compose exec -T db sh -c "pg_restore -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" --exit-on-error --single-transaction --clean --if-exists --no-owner \"/tmp/${PREV_DUMP_NAME}\"" && \
         docker compose exec -T db sh -c "psql -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" -c 'SELECT 1;' > /dev/null"; then
        docker compose exec -T db rm -f "/tmp/${PREV_DUMP_NAME}" >/dev/null 2>&1 || true
        echo " -> Base de datos revertida y verificada con éxito usando el respaldo preventivo." >&2
      else
        docker compose exec -T db rm -f "/tmp/${PREV_DUMP_NAME}" >/dev/null 2>&1 || true
        echo " [CRÍTICO] Falló el rollback de la base de datos." >&2
        rollback_ok=false
      fi
    fi

    if [ "${rollback_ok}" = true ]; then
      if [ "${WEB_DETENIDO}" = true ]; then
        docker compose start web >/dev/null 2>&1 || true
        WEB_DETENIDO=false
      fi
    else
      MANTENER_WEB_DETENIDO=true
      echo "==================================================================" >&2
      echo "[EMERGENCIA] La recuperación falló. El servicio web permanece DETENIDO." >&2
      echo "Respaldos conservados para recuperación manual:" >&2
      echo "  - Respaldo preventivo: ${CARPETA_PREV}" >&2
      echo "  - Respaldo seleccionado: ${CARPETA_RESPALDO}" >&2
      echo "==================================================================" >&2
    fi
  }
  trap rollback_principal ERR

  echo "Restaurando base de datos principal..."
  BD_MODIFICADA=true
  docker compose exec -T db sh -c "pg_restore -U \"\$POSTGRES_USER\" -d \"\$POSTGRES_DB\" --exit-on-error --single-transaction --clean --if-exists --no-owner \"/tmp/${DUMP_NAME}\""

  if [ -n "${MEDIA_FILE}" ]; then
    echo "Base de datos restaurada con éxito. Reemplazando documentos incluidos en el respaldo..."
    
    if [ -d "${TMP_DIR}/media" ]; then
      [ -d "media" ] && cp -a "media" "${ROLLBACK_DOCS}/"
      DOCS_MODIFICADOS=true
      rm -rf media
      mkdir -p media
      cp -r "${TMP_DIR}/media/." media/
    else
      echo " -> Carpeta 'media/' no incluida en el respaldo; se conserva intacta."
    fi

    if [ -d "${TMP_DIR}/documentos_privados" ]; then
      [ -d "documentos_privados" ] && cp -a "documentos_privados" "${ROLLBACK_DOCS}/"
      DOCS_MODIFICADOS=true
      rm -rf documentos_privados
      mkdir -p documentos_privados
      cp -r "${TMP_DIR}/documentos_privados/." documentos_privados/
    else
      echo " -> Carpeta 'documentos_privados/' no incluida en el respaldo; se conserva intacta."
    fi
  fi

  trap - ERR

  echo "[5/5] Registrando evidencia DESPUÉS de la restauración..."
  CONTEO_DESPUES=$(find media documentos_privados -type f 2>/dev/null | wc -l | tr -d ' ')
  echo " -> Archivos recuperados en entorno principal: ${CONTEO_DESPUES}"
  find media documentos_privados -type f 2>/dev/null | sort

  echo "Iniciando servicio web tras restauración íntegra..."
  docker compose start web
  WEB_DETENIDO=false
  echo "Restauración completada y plataforma iniciada correctamente."
fi
