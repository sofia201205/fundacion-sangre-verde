# Política y Procedimiento de Respaldo y Recuperación (Criterio A8)

## 1. Política de Respaldo de la Información
Para garantizar la continuidad operativa y resguardar la integridad de los datos de la **Plataforma Web de Gestión de la Fundación Sangre Verde** (requerimientos RNF03, RNF04, RNF05 y RNF06), se establecen los siguientes lineamientos:

* **Qué se respalda:** 
  1. Base de datos relacional **PostgreSQL** completa (usuarios, roles, beneficiarios, solicitudes de atención, historiales, postulaciones de voluntariado, aportantes, permutas y contenido institucional).
  2. Directorio de archivos digitales adjuntos protegidos (`media/`).
* **Frecuencia:** Respaldo lógico completo **diario** automatizado en horario de baja demanda (03:00 AM), más respaldos preventivos manuales antes de cada actualización o migración crítica.
* **Retención:** Se conservan **7 copias diarias** (última semana) y **4 copias semanales** (último mes). Cumplido este plazo, los respaldos antiguos se eliminan de forma irreversible respetando la privacidad de los datos.
* **Dónde se guardan:** En un almacenamiento externo aislado del servidor principal de producción, con acceso restringido exclusivamente al administrador técnico y cifrado en reposo.

---

## 2. Persistencia de Datos en Docker
La infraestructura del sistema utiliza volúmenes persistentes configurados en `docker-compose.yml` (asociados a `/var/lib/postgresql/data` en el contenedor `db`):

* **Al detener o recrear contenedores (`docker compose down` / `docker compose up -d`):** Los datos de PostgreSQL **persisten intactos**, ya que el volumen vive fuera del ciclo de vida del contenedor.
* **Al eliminar volúmenes (`docker compose down -v`):** Los datos almacenados en el contenedor se eliminan por completo. En este escenario crítico es obligatorio ejecutar el procedimiento de restauración desde la copia de seguridad más reciente.

---

## 3. Procedimiento de Respaldo (`pg_dump`)
Para generar una copia de seguridad reproducible en formato comprimido (`.dump`) con el sistema en ejecución:

```bash
# 1. Crear directorio local de respaldos (excluido de Git)
mkdir -p backups

# 2. Generar volcado lógico dentro del contenedor de PostgreSQL
docker compose exec -T db sh -c "pg_dump -U \$POSTGRES_USER -d \$POSTGRES_DB -F c -f /tmp/respaldo_fsv.dump"

# 3. Extraer el archivo al servidor anfitrión con marca de tiempo
docker compose cp db:/tmp/respaldo_fsv.dump ./backups/respaldo_fsv_\$(date +%Y%m%d_%H%M%S).dump
```

---

## 4. Procedimiento de Recuperación (`pg_restore`)
Para restablecer la base de datos ante una pérdida o corrupción de información:

```bash
# 1. Copiar el archivo de respaldo hacia el contenedor de base de datos
docker compose cp ./backups/<NOMBRE_ARCHIVO>.dump db:/tmp/respaldo_fsv.dump

# 2. Restaurar la base de datos limpiando objetos previos
docker compose exec -T db sh -c "pg_restore -U \$POSTGRES_USER -d \$POSTGRES_DB --clean --if-exists /tmp/respaldo_fsv.dump"
```

---

## 5. Evidencia de Prueba Realizada

### Paso 1: Conteo de registros inicial (Antes)
Se verificó el estado inicial de la tabla `usuarios_usuario` en PostgreSQL antes de realizar cambios.
![Conteo inicial](evidencias/01_conteo_antes.png)

### Paso 2: Ejecución del respaldo (`pg_dump`)
Se ejecutó el comando de respaldo y se comprobó la generación correcta del archivo `.dump`.
![Ejecución pg_dump](evidencias/02_ejecucion_pg_dump.png)

### Paso 3: Simulación de pérdida de datos
Se eliminó un registro de prueba desde el panel administrativo de Django y se confirmó que el conteo en PostgreSQL descendió a `0`.
![Simulación de pérdida](evidencias/03_simulacion_perdida.png)

### Paso 4: Restauración y verificación (Después)
Se ejecutó `pg_restore` con el respaldo generado y se comprobó que el registro eliminado volvió a estar disponible en la base de datos y en la interfaz web.
![Restauración exitosa](evidencias/04_restauracion_despues.png)
