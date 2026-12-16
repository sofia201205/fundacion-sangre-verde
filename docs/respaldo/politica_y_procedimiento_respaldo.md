Política y Procedimiento de Respaldo y Recuperación (Criterio A8)


1. Política de Respaldo vs. Mecanismo Implementado

Para garantizar la continuidad operativa y resguardar la integridad de los datos de la Plataforma Web de Gestión de la Fundación Sangre Verde (requerimientos RNF03, RNF04, RNF05 y RNF06), se diferencia explícitamente entre la política institucional propuesta para producción (sujeta al entorno de hosting definitivo) y los mecanismos técnicos efectivamente implementados y verificados en este repositorio:

Aspecto	Mecanismo Implementado (Actual)	Política Propuesta (Entorno Productivo)
Alcance del respaldo
	Base de datos relacional PostgreSQL completa (.dump) + directorios locales de archivos adjuntos media/ y documentos_privados/ (comprimidos en .zip / .tar.gz) con sumas de verificación .sha256.	Mismo alcance completo (base de datos + almacenamiento de archivos públicos y privados).
Ejecución y frecuencia
	Ejecución manual bajo demanda mediante scripts oficiales (scripts/backup_db.ps1 en Windows y scripts/backup_db.sh en Linux/macOS).	Ejecución automatizada programada diaria en horario de baja demanda (03:00 AM) mediante Programador de Tareas o cron, más respaldos preventivos manuales antes de migraciones críticas.
Almacenamiento y retención
	Directorio local ./backups/ (excluido del control de versiones mediante .gitignore) con rotación manual.	Almacenamiento externo aislado del servidor principal con cifrado en reposo (RNF03), conservando 7 copias diarias y 4 copias semanales con depuración irreversible posterior (RNF05).
Controles de seguridad en restauración
	Verificación SHA-256 y de estructura interna, confirmación explícita (CONFIRMAR), detención del servicio web (docker compose stop web) en entorno principal, respaldo preventivo verificado, restauración atómica (--exit-on-error --single-transaction), orden seguro con rollback automático ante fallos y soporte para BD alternativa aislada.	Mismos controles obligatorios más restricción de acceso por permisos de sistema operativo y registro en bitácora de auditoría.


2. Persistencia de Datos en Docker

La infraestructura del sistema utiliza volúmenes persistentes configurados en docker-compose.yml (asociados a /var/lib/postgresql/data en el contenedor db):
• Al detener o recrear contenedores (docker compose down / docker compose up -d): Los datos de PostgreSQL persisten intactos, ya que el volumen vive fuera del ciclo de vida del contenedor.
• Al eliminar volúmenes (docker compose down -v): Los datos almacenados en el contenedor se eliminan por completo. En este escenario crítico es obligatorio ejecutar el procedimiento de restauración desde la copia de seguridad más reciente.

3. Procedimiento de Respaldo (backup_db.ps1 / backup_db.sh)

Los scripts oficiales generan una carpeta con marca de tiempo dentro de ./backups/respaldo_fsv_AAAAMMDD_HHMMSS/ que contiene el volcado binario de PostgreSQL (.dump), los directorios media/ y documentos_privados/ empaquetados y sus respectivas firmas de integridad .sha256.

Controles ejecutados automáticamente

• Validación de PostgreSQL: Verifica la estructura interna del volcado con pg_restore --list y comprueba que el archivo .dump resultante no esté vacío.
• Validación estructural de documentos: Comprueba mediante tar -tzf que el archivo comprimido contenga explícitamente las carpetas esperadas (media/ y/o documentos_privados/).
• Integridad SHA-256 y limpieza ante fallos: Genera y verifica de inmediato los archivos .sha256. Si ocurre cualquier error durante el proceso, se elimina automáticamente la carpeta de respaldo incompleta para evitar copias corruptas.

Ejecución en Windows (PowerShell)

powershell
# 1. Habilitar ejecución de scripts en la sesión actual (si es necesario)
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# 2. Ejecutar el script oficial de respaldo
.\scripts\backup_db.ps1
Usa el código con precaución.

Ejecución en Linux / macOS / Git Bash

bash
chmod +x ./scripts/backup_db.sh
./scripts/backup_db.sh
Usa el código con precaución.

4. Procedimiento de Recuperación Segura (restore_db.ps1 / restore_db.sh)

Antes de intervenir cualquier dato, los scripts validan las sumas SHA-256 de los archivos de respaldo, extraen el contenido en un directorio temporal aislado para verificar la estructura de carpetas (media/ y documentos_privados/), comprueban la legibilidad del .dump con pg_restore --list y registran el inventario inicial de archivos.

Modo A: Restauración aislada en base de datos alternativa (Pruebas)

Permite validar un respaldo sin detener ni alterar el entorno productivo:
• Validación de base destino: Verifica que el nombre de la base alternativa sea válido y distinto de la base principal ($POSTGRES_DB) o bases del sistema. Si la base alternativa ya existe, exige escribir CONFIRMAR antes de eliminarla y recrearla.
• Restauración atómica y aislamiento de archivos: Ejecuta pg_restore con --exit-on-error --single-transaction --no-owner sobre la base alternativa y extrae los documentos en ./backups/prueba_aislada_AAAAMMDD_HHMMSS/ sin modificar media/ ni documentos_privados/ en producción.

Modo B: Restauración sobre el entorno principal

⚠️ ADVERTENCIA DE SEGURIDAD (--clean): La restauración sobre el entorno principal utiliza --clean --if-exists, lo que elimina y recrea las tablas existentes en PostgreSQL y reemplaza los directorios media/ y documentos_privados/.
Para proteger la integridad de la información, el script ejecuta estrictamente los siguientes controles:
1. Confirmación explícita: Exige ingresar exactamente la palabra CONFIRMAR antes de iniciar.
2. Detención del servicio web: Ejecuta docker compose stop web antes de intervenir la base de datos o los archivos, evitando escrituras concurrentes.
3. Respaldo preventivo verificado: Crea una copia completa del estado previo en ./backups/preventivo_pre_restore_AAAAMMDD_HHMMSS/, validando sus sumas SHA-256, la lectura con pg_restore --list y la estructura interna del comprimido.
4. Orden seguro de restauración: Restaura primero PostgreSQL mediante pg_restore --clean --if-exists --no-owner --exit-on-error --single-transaction. Solo cuando la base de datos finaliza sin errores se reemplazan los directorios media/ y documentos_privados/.
5. Recuperación ante fallos (Rollback) y reactivación: Si falla la restauración de PostgreSQL o la copia de documentos, el script revierte automáticamente los archivos desde su respaldo temporal, restaura la base de datos desde el respaldo preventivo y vuelve a iniciar el contenedor web (docker compose start web).

Ejecución en Windows (PowerShell)

powershell
# 1. Ejecutar restauración segura sobre una base de datos alternativa aislada (recomendado para pruebas)
.\scripts\restore_db.ps1 -CarpetaRespaldo ".\backups\respaldo_fsv_AAAAMMDD_HHMMSS" -BdDestino "fsv_aislada"

# 2. Para restaurar sobre la base de datos principal del entorno, omitir -BdDestino:
# .\scripts\restore_db.ps1 -CarpetaRespaldo ".\backups\respaldo_fsv_AAAAMMDD_HHMMSS"
Usa el código con precaución.

Ejecución en Linux / macOS / Git Bash

bash
chmod +x ./scripts/restore_db.sh

# 1. Sobre base de datos alternativa aislada (recomendado para pruebas):
./scripts/restore_db.sh ./backups/respaldo_fsv_AAAAMMDD_HHMMSS fsv_aislada

# 2. Sobre base de datos principal:
# ./scripts/restore_db.sh ./backups/respaldo_fsv_AAAAMMDD_HHMMSS
Usa el código con precaución.

5. Evidencia de Pruebas Realizadas


Paso 1: Conteo de registros inicial (Antes)

Se verificó el estado inicial de la tabla usuarios_usuario en PostgreSQL antes de realizar cambios.

Paso 2: Ejecución del respaldo (pg_dump)

Se ejecutó el respaldo y se comprobó la generación correcta del archivo .dump.

Paso 3: Simulación de pérdida de datos

Se eliminó un registro de prueba desde el panel administrativo de Django y se confirmó que el conteo en PostgreSQL descendió a 0.

Paso 4: Restauración y verificación de registros (Después)

Se ejecutó pg_restore con el respaldo generado y se comprobó que el registro eliminado volvió a estar disponible en la base de datos y en la interfaz web.

Paso 5: Ejecución integral del script oficial en Windows PowerShell (restore_db.ps1)

Se validó la ejecución completa del script scripts/restore_db.ps1 en Windows sobre la base de datos aislada fsv_aislada, evidenciando la advertencia de --clean, la detención del servicio web, la creación del respaldo preventivo, la restauración transaccional (--exit-on-error --single-transaction), la recuperación de media/ y documentos_privados/ y la finalización con código de salida 0.

