# Configuración de correo electrónico

## 1. Objetivo

Permitir el envío de correos electrónicos para la recuperación de contraseña y otras funcionalidades de la plataforma, sin almacenar credenciales en el repositorio.

## 2. Entorno local

La configuración predeterminada utiliza EMAIL_MODE=console.

Los correos se muestran en la consola de Django y no se envían a destinatarios reales. Los logs deben mantenerse privados, ya que pueden contener enlaces de recuperación de contraseña.

## 3. Configuración institucional

Para habilitar el envío real, configurar las siguientes variables en el archivo .env:

```ini
EMAIL_MODE=smtp
DEFAULT_FROM_EMAIL=correo_institucional
SMTP_HOST=servidor_smtp
SMTP_PORT=
SMTP_USERNAME=usuario_autorizado
SMTP_PASSWORD=credencial_autorizada
SMTP_SECURITY=starttls
```

Si SMTP_PORT queda vacio, se utiliza automaticamente 587 con STARTTLS o 465 con SSL. Para utilizar SSL, configurar SMTP_SECURITY=ssl. Un puerto explicito valido tiene prioridad. Se rechazan valores no numericos y puertos fuera del rango 1 a 65535.

El remitente debe estar autorizado por el proveedor de correo.

Después de actualizar las variables, recrear el servicio web:

```bash
docker compose up -d --force-recreate web
```

## 4. Seguridad

- Las credenciales deben permanecer fuera del repositorio.
- Se admite cifrado mediante STARTTLS o SSL.
- Se rechaza una configuración SMTP con servidor, usuario o contraseña vacíos.
- Se establece un tiempo de espera de conexión de 15 segundos.
- Las credenciales SMTP se proporcionan únicamente al servicio web de Docker.

## 5. Pruebas realizadas — 14/12/2026

| Prueba | Resultado |
|---|---|
| Configuración por consola | Exitosa |
| Configuración SMTP STARTTLS, puerto 587 | Exitosa |
| Configuración SMTP SSL, puerto 465 | Exitosa |
| Rechazo de configuración SMTP incompleta | Exitoso |
| Validación de Docker Compose | Sin errores |
| Comprobación general de Django | 0 problemas |

Las pruebas SMTP se realizaron con datos ficticios, sin establecer conexiones externas ni enviar correos reales.

## 5.1 Correcciones y validaciones — 15/12/2026

Se incorporaron las observaciones de la revision independiente del PR #124.

| Prueba | Resultado |
|---|---|
| Puerto predeterminado STARTTLS | 587 - Correcto |
| Puerto predeterminado SSL | 465 - Correcto |
| Puerto personalizado | 2465 - Correcto |
| Puerto no numerico | Rechazado |
| Puerto 0 | Rechazado |
| Puerto 65536 | Rechazado |
| Configuracion Docker Compose | Sin errores |
| Verificacion de SSL y STARTTLS dentro de Docker | Exitosa |
| Recuperacion de contrasena | 3/3 pruebas aprobadas |
| Regresion general | 255/255 pruebas aprobadas |

La recuperacion de contrasena fue validada mediante correo en memoria de Django, incluyendo la sincronizacion de contrasenas, la invalidacion del enlace despues de su uso y el rechazo de cuentas inactivas o correos desconocidos.

Las pruebas generales finalizaron en 177,284 segundos, sin fallos ni errores, utilizando PostgreSQL en un entorno aislado.

No se enviaron correos reales ni se modifico la base de datos original.

## 6. Pendientes para producción

- Obtener credenciales institucionales autorizadas.
- Verificar la entrega efectiva de correos.
- Validar la recepcion efectiva y el uso del enlace de recuperacion mediante el servidor SMTP institucional.
- Comprobar los recordatorios y demás funcionalidades que utilizan correo electrónico.

La configuración implementada permite preparar el envío real, pero no acredita todavía su funcionamiento en producción.