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
SMTP_PORT=587
SMTP_USERNAME=usuario_autorizado
SMTP_PASSWORD=credencial_autorizada
SMTP_SECURITY=starttls
```

Para utilizar SSL, configurar SMTP_SECURITY=ssl y SMTP_PORT=465, según las instrucciones del proveedor.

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

## 6. Pendientes para producción

- Obtener credenciales institucionales autorizadas.
- Verificar la entrega efectiva de correos.
- Validar la recuperación de contraseña de extremo a extremo.
- Comprobar los recordatorios y demás funcionalidades que utilizan correo electrónico.

La configuración implementada permite preparar el envío real, pero no acredita todavía su funcionamiento en producción.