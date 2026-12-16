
# Fundación Sangre Verde

## 1. Descripción del sistema

Sistema de información desarrollado para la Fundación Sangre Verde, destinado a facilitar la gestión de solicitudes de atención, beneficiarios, profesionales, voluntariado, aportes, donaciones, permutas y contenido institucional.

Proyecto desarrollado para la asignatura Desarrollo de SIA de la Universidad Católica del Norte.

## 2. Tecnologías utilizadas

- Python 3.14.
- Django.
- PostgreSQL 16.
- Docker y Docker Compose.
- HTML, CSS y JavaScript.
- Git y GitHub.
- WhiteNoise para archivos estáticos.

## 3. Requisitos de instalación

- Git.
- Docker Desktop.
- Conexión a Internet para descargar las dependencias.
- Navegador web.

No es necesario instalar Python ni PostgreSQL directamente en el computador si se utiliza Docker.

## 4. Instalación desde cero

### 4.1. Clonar el repositorio

```bash
git clone https://github.com/sofia201205/fundacion-sangre-verde.git
cd fundacion-sangre-verde
```

### 4.2. Configurar las variables de entorno

En PowerShell:

```powershell
Copy-Item .env.example .env
```

En CMD (Símbolo del sistema de Windows):

```cmd
copy .env.example .env
```

Abrir el archivo .env y reemplazar los valores de ejemplo por claves y contraseñas seguras.

Mantener DEBUG=False y POSTGRES_HOST=db para la configuración local de entrega mediante Docker.

El usuario administrador de PostgreSQL y el usuario de Django deben tener contraseñas diferentes.

El archivo .env contiene información privada y no debe subirse a GitHub.

### 4.3. Construir la imagen

```bash
docker compose build web
```

### 4.4. Iniciar PostgreSQL

```bash
docker compose up -d db
```

En una instalación nueva, PostgreSQL ejecutará automáticamente el script ubicado en docker/postgres/ para crear el usuario restringido de la aplicación.

Comprobar que PostgreSQL esté listo antes de continuar:

En PowerShell o Bash:

```bash
docker compose exec db sh -c 'PGUSER=$POSTGRES_USER PGDATABASE=$POSTGRES_DB pg_isready'
```

En CMD:

```cmd
docker compose exec db sh -c "PGUSER=$POSTGRES_USER PGDATABASE=$POSTGRES_DB pg_isready"
```

### 4.5. Ejecutar las migraciones

```bash
docker compose run --rm maintenance python manage.py migrate
```

Las migraciones crean las tablas y cargan los cuatro roles iniciales del sistema.

### 4.6. Crear una cuenta de administración de Django

```bash
docker compose run --rm maintenance python manage.py createsuperuser
```

Ingresar los datos solicitados y utilizar una contraseña segura.

Esta cuenta permite acceder al administrador de Django. Los perfiles funcionales de la plataforma deben configurarse según sus respectivos roles.

### 4.7. Iniciar la plataforma

```bash
docker compose up -d
```

Abrir en el navegador:

http://localhost:8000/

Panel de administración de Django:

http://localhost:8000/admin/

## 5. Roles del sistema

### Administrador general
Gestiona usuarios, roles, permisos y configuración administrativa.

### Coordinador de área
Revisa solicitudes de atención y gestiona la asignación de profesionales según su área.

### Profesional
Consulta solicitudes asignadas, administra su disponibilidad y registra atenciones.

### Solicitante
Accede a las funcionalidades de solicitud de atención y seguimiento correspondientes a su perfil.

## 6. Módulos principales

- Usuarios y autenticación.
- Solicitudes de atención.
- Coordinación y asignación de profesionales.
- Calendario y atenciones.
- Voluntariado.
- Donaciones y aportes.
- Permutas.
- Noticias e información institucional.

## 7. Seguridad

El sistema incorpora las siguientes medidas:

- Credenciales mediante variables de entorno.
- Archivo .env excluido de Git y de la imagen Docker.
- DEBUG desactivado en la configuración de entrega local.
- Dominios autorizados mediante ALLOWED_HOSTS.
- Protección CSRF.
- Acceso diferenciado mediante roles y permisos.
- Usuario de PostgreSQL exclusivo para Django, sin privilegios de superusuario.
- Puerto de PostgreSQL no publicado en el equipo anfitrión.
- Separación de las credenciales de administración y aplicación.
- Almacenamiento separado de documentos privados.
- Gestión de archivos estáticos mediante WhiteNoise.

El servicio maintenance se utiliza exclusivamente para tareas administrativas, migraciones y pruebas.

## 8. Pruebas automatizadas

Para ejecutar las pruebas:

```bash
docker compose run --rm maintenance python manage.py test
```

Para comprobar la configuración de Django:

```bash
docker compose exec web python manage.py check
```

Para consultar migraciones pendientes:

```bash
docker compose exec web python manage.py migrate --plan
```

## 9. Datos de prueba

El proyecto incluye el comando crear_datos_prueba para generar profesionales, solicitantes, beneficiarios, áreas, solicitudes y atenciones ficticias.

Este comando requiere DEBUG=True y debe utilizarse únicamente en una base de datos aislada de desarrollo.

No debe ejecutarse sobre la base de datos del cliente.

## 10. Actualización del código

Después de incorporar cambios al código fuente o a las plantillas, reconstruir la imagen:

```bash
docker compose up -d --build
```

Si existen migraciones nuevas, ejecutarlas mediante el servicio maintenance.

Las instalaciones anteriores que todavía utilizan PostgreSQL con el usuario administrador requieren configurar previamente el nuevo usuario restringido. No se debe eliminar el volumen existente para realizar esta actualización.

## 11. Detener el sistema

```bash
docker compose stop
```

Los datos de PostgreSQL se conservan mediante un volumen persistente de Docker.

No ejecutar docker compose down -v sobre una instalación con datos que deban conservarse.

## 12. Alcance del despliegue

La configuración documentada corresponde a una instalación local mediante Docker. Un despliegue público requiere configuración adicional de servidor de producción, dominio, HTTPS, correo electrónico y seguridad.

## 13. Equipo de desarrollo

- Sofía: Scrum Master.
- Belén: Product Owner.
- Paula.
- Stefania.
- Javiera.
- Krishna.
- Mariana.

Universidad Católica del Norte — Desarrollo de SIA, 2026.


## 14. Actualización de instalaciones existentes

Para integrantes que ya tienen el sistema instalado:

1. Realizar un respaldo de la base de datos antes de actualizar.
2. Descargar los cambios desde GitHub.
3. Conservar las credenciales existentes de PostgreSQL en el archivo .env.
4. Incorporar las nuevas variables DJANGO_DB_USER y DJANGO_DB_PASSWORD.
5. Configurar DEBUG=False y ALLOWED_HOSTS.
6. Crear el usuario restringido de PostgreSQL si todavía no existe, siguiendo el procedimiento de actualización.
7. Reconstruir la imagen de Django.
8. Ejecutar las migraciones mediante el servicio maintenance.
9. Verificar el funcionamiento de la plataforma.

No eliminar el volumen de PostgreSQL ni reemplazar el archivo .env existente.

El script de inicialización de PostgreSQL se ejecuta automáticamente únicamente cuando el volumen de la base de datos es nuevo.


### 14.1. Configurar el usuario restringido en una base de datos existente

Después de realizar un respaldo y configurar las nuevas variables en .env, iniciar PostgreSQL:

```bash
docker compose up -d db
```

Ingresar a PostgreSQL:

```bash
docker compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB"'
```

Los siguientes comandos consideran los nombres de usuario y base de datos definidos en .env.example.

Comprobar si existe el usuario de la aplicación:

```sql
SELECT rolname FROM pg_roles WHERE rolname = 'sangre_verde';
```

Si no existe, crearlo:

```sql
CREATE ROLE sangre_verde LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
```

Configurar su contraseña:

```sql
\password sangre_verde
```

Utilizar la misma contraseña configurada en DJANGO_DB_PASSWORD del archivo .env.

Conceder los permisos necesarios:

```sql
GRANT CONNECT ON DATABASE fundacion_sangre_verde TO sangre_verde;

GRANT USAGE ON SCHEMA public TO sangre_verde;

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO sangre_verde;

GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO sangre_verde;

ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO sangre_verde;

ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT USAGE, SELECT ON SEQUENCES TO sangre_verde;
```

Salir de PostgreSQL:

```sql
\q
```

Reconstruir la imagen y ejecutar las migraciones:

```bash
docker compose build web
docker compose run --rm maintenance python manage.py migrate
docker compose up -d
```

Comprobar el funcionamiento:

```bash
docker compose exec web python manage.py check
```

Abrir http://localhost:8000/ y verificar las funcionalidades.

No eliminar el volumen de PostgreSQL durante este procedimiento.


## 15. Manual de usuario

Consulta el [manual de usuario](docs/manual/README.md) para conocer los pasos de uso de la plataforma.

Consulta también el [manual de administración y coordinación](docs/manual/administracion-y-coordinacion.md).

## 16. Respaldo y Recuperación de la Base de Datos

Las instrucciones paso a paso para el administrador del sistema, junto con la política de retención y las evidencias de recuperación ante fallos, se encuentran documentadas en:

## 16. Respaldo y Recuperación de la Base de Datos

Las instrucciones paso a paso para el administrador del sistema, junto con la política de retención y las evidencias de recuperación ante fallos, se encuentran documentadas en:

* **Guía y política completa:** [Política y Procedimiento de Respaldo](docs/respaldo/politica_y_procedimiento_respaldo.md)
* **Scripts automatizados (Linux/macOS):** `scripts/backup_db.sh` (generar respaldo) y `scripts/restore_db.sh` (restaurar base de datos)
* **Scripts automatizados (Windows):** `scripts/backup_db.ps1` (generar respaldo) y `scripts/restore_db.ps1` (restaurar base de datos)


