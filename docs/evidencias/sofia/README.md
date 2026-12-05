# Evidencias individuales - Sofía Parra

## 1. Información general

- Proyecto: Fundación Sangre Verde.
- Universidad: Universidad Católica del Norte.
- Asignatura: Desarrollo de SIA.
- Responsable: Sofía Parra.
- Rol: Scrum Master y desarrolladora.
- Periodo documentado: 1 al 4 de diciembre de 2026.

## 2. Modificaciones realizadas

### Autenticación y usuarios

- Corrección del inicio de sesión y redirección según el rol.
- Implementación de recuperación de contraseña en entorno local.
- Implementación y mejora del registro público.
- Validación de RUT, datos personales y contraseñas.
- Habilitación y deshabilitación de cuentas.
- Administración de usuarios y roles.
- Incorporación de la opción de mostrar y ocultar contraseña.

### Solicitudes y atenciones

- Creación y consulta de solicitudes por el solicitante.
- Restricción de solicitudes según el área del coordinador.
- Corrección de errores en la revisión y asignación.
- Vinculación de solicitudes con el módulo del profesional.
- Pruebas de registro, edición y anulación de atenciones.
- Recuperación y verificación de notificaciones.
- Incorporación de fotografías y documentos adjuntos.
- Validación de archivos y permisos de descarga.

### Usabilidad y navegación

- Mejora del formulario de registro público.
- Mejora de la pantalla de inicio de sesión.
- Menú superior diferenciado por roles.
- Página de inicio personalizada para cada perfil.
- Unificación del menú superior y pie de página.
- Adaptación visual a dispositivos móviles.
- Incorporación de una página personalizada de acceso restringido (403).

### Integración del proyecto

- Revisión e integración de contribuciones del equipo.
- Resolución de conflictos entre ramas.
- Corrección de inconsistencias de modelos y migraciones.
- Pruebas de funcionamiento de los módulos integrados.
- Actualización de la rama principal.

## 3. Pruebas realizadas

| Prueba | Resultado observado |
|---|---|
| Registro público | Registro exitoso |
| RUT duplicado | Rechazado correctamente |
| Contraseña no válida | Rechazada correctamente |
| Cuenta pendiente de habilitación | Acceso restringido |
| Inicio de sesión por roles | Correcto en los cuatro perfiles probados |
| Recuperación de contraseña | Correcta en entorno local |
| Creación de solicitudes | Correcta |
| Restricción por área | Correcta en los casos probados |
| Asignación de profesional | Correcta para beneficiario titular |
| Registro y edición de atención | Correctos en las pruebas realizadas |
| Anulación de atención | Correcta |
| Notificaciones | Visualizadas por el solicitante |
| Carga y descarga de fotografías | Correcta |
| Archivo de imagen inválido | Rechazado |
| Acceso no autorizado | Restringido |
| Menús personalizados | Correctos según los perfiles probados |
| Visualización móvil | Verificada mediante simulación |
| Página de error 403 | Visualizada correctamente |
| Aporte mensual | Registro de prueba exitoso |
| Solicitud de permuta | Registro y aprobación de prueba exitosos |

## 4. Verificación técnica

Comprobaciones realizadas el 4 de diciembre de 2026:

- git status: repositorio limpio y actualizado.
- python manage.py check: sin errores detectados.
- python manage.py makemigrations --check --dry-run --noinput: sin cambios detectados.
- python manage.py migrate --plan: sin migraciones pendientes.

## 5. Trazabilidad en GitHub

### Pull Requests

- [PR #95 - Corrección de permisos y redirección](../../../../pull/95)
- [PR #97 - Registro, recuperación de contraseña, solicitudes y permisos](../../../../pull/97)
- [PR #100 - Mejoras de registro, navegación por roles y accesibilidad](../../../../pull/100)

### Commits relevantes

- d42f6f2: implementación de registro, recuperación de contraseña, solicitudes, documentos y permisos.
- 1abb50a: mejoras de usabilidad y validaciones del registro público.
- 54e1c27: mejoras de accesibilidad y usabilidad del inicio de sesión.
- c20a3bd: mejoras de navegación por roles y acceso restringido.
- 06a95a3: integración del Pull Request #100 en main.

## 6. Evidencias visuales

Las evidencias se encuentran organizadas cronológicamente:

- [30 de noviembre y 1 de diciembre - 9 capturas](capturas/30_noviembre_01_diciembre/README.md)
- [1 al 3 de diciembre - 97 capturas](capturas/01_al_03_diciembre/README.md)
- [4 de diciembre - 113 capturas](capturas/04_diciembre/README.md)

**Total: 219 capturas.**

[Consultar índice completo de evidencias](capturas/README.md)


## 7. Observaciones y pendientes

- Verificar el envío real de correos mediante SMTP.
- Completar las pruebas con beneficiarios familiares.
- Verificar la integración con el calendario de atenciones.
- Continuar las pruebas de usabilidad y privacidad.
- Realizar las comprobaciones finales en el entorno de entrega.

Las pruebas fueron realizadas en un entorno local con datos de prueba. Los resultados corresponden a los escenarios comprobados y no constituyen una auditoría integral de seguridad ni de accesibilidad.

## 8. Conclusión

Las modificaciones realizadas permitieron mejorar la autenticación, la gestión de usuarios, los permisos, la navegación y la integración de los módulos del sistema.

Los cambios del Pull Request #100 fueron integrados correctamente en main el 4 de diciembre de 2026, verificándose posteriormente que no existieran errores de configuración de Django ni migraciones pendientes.
