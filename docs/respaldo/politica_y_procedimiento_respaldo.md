# Política y Procedimiento de Respaldo y Recuperación (Criterio A8)

## 1. Política de Respaldo vs. Mecanismo Implementado
Para garantizar la continuidad operativa y resguardar la integridad de los datos de la **Plataforma Web de Gestión de la Fundación Sangre Verde** (requerimientos RNF03, RNF04, RNF05 y RNF06), se diferencia explícitamente entre la **política institucional propuesta para producción** (sujeta al entorno de hosting definitivo) y los **mecanismos técnicos efectivamente implementados y verificados** en este repositorio:

| Aspecto | Mecanismo Implementado (Actual) | Política Propuesta (Entorno Productivo) |
| :--- | :--- | :--- |
| **Alcance del respaldo** | Base de datos relacional **PostgreSQL** completa (`.dump`) + directorios locales de archivos adjuntos **`media/`** y **`documentos_privados/`** (comprimidos en `.zip` / `.tar.gz`). | Mismo alcance completo (base de datos + almacenamiento de archivos públicos y privados). |
| **Ejecución y frecuencia** | Ejecución **manual bajo demanda** mediante scripts oficiales (`scripts/backup_db.ps1` en Windows y `scripts/backup_db.sh` en Linux/macOS). | Ejecución **automatizada programada** diaria en horario de baja demanda (03:00 AM) mediante Programador de Tareas o `cron`, más respaldos preventivos manuales antes de migraciones críticas. |
| **Almacenamiento y retención** | Directorio local `./backups/` (excluido del control de versiones mediante `.gitignore`) con rotación manual. | Almacenamiento externo aislado del servidor principal con cifrado en reposo (**RNF03**), conservando **7 copias diarias** y **4 copias semanales** con depuración irreversible posterior (**RNF05**). |
| **Controles de seguridad en restauración** | Advertencia explícita antes de usar `--clean` con confirmación manual (`CONFIRMAR`), detención del servicio web (`docker compose stop web`), respaldo preventivo automático previo a sobrescribir, soporte para BD aislada y banderas `--exit-on-error` y `--single-transaction`. | Mismos controles obligatorios más restricción de acceso por permisos de sistema operativo y registro en bitácora de auditoría. |

---

## 2. Persistencia de Datos en Docker
La infraestructura del sistema utiliza volúmenes persistentes configurados en `docker-compose.yml` (asociados a `/var/lib/postgresql/data` en el contenedor `db`):

* **Al detener o recrear contenedores (`docker compose down` / `docker compose up -d`):** Los datos de PostgreSQL **persisten intactos**, ya que el volumen vive fuera del ciclo de vida del contenedor.
* **Al eliminar volúmenes (`docker compose down -v`):** Los datos almacenados en el contenedor se eliminan por completo. En este escenario crítico es obligatorio ejecutar el procedimiento de restauración desde la copia de seguridad más reciente.

---

## 3. Procedimiento de Respaldo (`backup_db.ps1` / `backup_db.sh`)
Los scripts oficiales generan una carpeta con marca de tiempo dentro de `./backups/respaldo_fsv_AAAAMMDD_HHMMSS/` que contiene el volcado binario de PostgreSQL (`.dump`) y los directorios `media/` y `documentos_privados/` empaquetados.

### Ejecución en Windows (PowerShell)
```powershell
# 1. Habilitar ejecución de scripts en la sesión actual (si es necesario)
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 2. Ejecutar el script oficial de respaldo
.\scripts\backup_db.ps1
```

### Ejecución en Linux / macOS / Git Bash
```bash
chmod +x ./scripts/backup_db.sh
./scripts/backup_db.sh
```

---

## 4. Procedimiento de Recuperación Segura (`restore_db.ps1` / `restore_db.sh`)

> **⚠️ ADVERTENCIA DE SEGURIDAD (`--clean`):** El procedimiento de restauración utiliza las opciones `--clean --if-exists`, las cuales **eliminan y recrean** las tablas y objetos existentes en la base de datos destino, además de reemplazar las carpetas `media/` y `documentos_privados/`. Por seguridad, el script exige confirmación explícita (`CONFIRMAR`), detiene el servicio web durante la operación y genera automáticamente un respaldo preventivo en `./backups/preventivo_AAAAMMDD_HHMMSS/` antes de sobrescribir.

### Ejecución en Windows (PowerShell)
Para pruebas de recuperación se recomienda apuntar a una **base de datos aislada** creada previamente (ej. `fsv_aislada`):

```powershell
# 1. Crear base de datos aislada para validación (opcional, recomendado para pruebas)
docker compose exec -T db sh -c 'createdb -U \$POSTGRES_USER fsv_aislada'

# 2. Ejecutar restauración segura sobre la base de datos aislada
.\scripts\restore_db.ps1 -CarpetaRespaldo ".\backups\respaldo_fsv_AAAAMMDD_HHMMSS" -BdDestino "fsv_aislada"

# Para restaurar sobre la base de datos principal del entorno, omitir -BdDestino:
# .\scripts\restore_db.ps1 -CarpetaRespaldo ".\backups\respaldo_fsv_AAAAMMDD_HHMMSS"
```

### Ejecución en Linux / macOS / Git Bash
```bash
chmod +x ./scripts/restore_db.sh
# Sobre base de datos aislada:
./scripts/restore_db.sh ./backups/respaldo_fsv_AAAAMMDD_HHMMSS fsv_aislada

# Sobre base de datos principal:
# ./scripts/restore_db.sh ./backups/respaldo_fsv_AAAAMMDD_HHMMSS
```

Internamente, ambos scripts ejecutan `pg_restore` con `--clean --if-exists --no-owner --exit-on-error --single-transaction`, garantizando que ante cualquier error la transacción se revierta por completo sin dejar la base de datos en estado inconsistente.

---

## 5. Evidencia de Pruebas Realizadas

### Paso 1: Conteo de registros inicial (Antes)
Se verificó el estado inicial de la tabla `usuarios_usuario` en PostgreSQL antes de realizar cambios.
![Conteo inicial](evidencias/01_conteo_antes.png)

### Paso 2: Ejecución del respaldo (`pg_dump`)
Se ejecutó el respaldo y se comprobó la generación correcta del archivo `.dump`.
![Ejecución pg_dump](evidencias/02_ejecucion_pg_dump.png)

### Paso 3: Simulación de pérdida de datos
Se eliminó un registro de prueba desde el panel administrativo de Django y se confirmó que el conteo en PostgreSQL descendió a `0`.
![Simulación de pérdida](evidencias/03_simulacion_perdida.png)

### Paso 4: Restauración y verificación de registros (Después)
Se ejecutó `pg_restore` con el respaldo generado y se comprobó que el registro eliminado volvió a estar disponible en la base de datos y en la interfaz web.
![Restauración exitosa](evidencias/04_restauracion_despues.png)

### Paso 5: Ejecución integral del script oficial en Windows PowerShell (`restore_db.ps1`)
Se validó la ejecución completa del script `scripts/restore_db.ps1` en Windows sobre la base de datos aislada `fsv_aislada`, evidenciando la advertencia de `--clean`, la detención del servicio web, la creación del respaldo preventivo, la restauración transaccional (`--exit-on-error --single-transaction`), la recuperación de `media/` y `documentos_privados/` y la finalización con código de salida `0`.
![Restauración completa en PowerShell](evidencias/05_restauracion_script_windows.png)

