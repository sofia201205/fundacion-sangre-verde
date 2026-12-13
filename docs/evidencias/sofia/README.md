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

- [PR #95 - Corrección de permisos y redirección](https://github.com/sofia201205/fundacion-sangre-verde/pull/95)
- [PR #97 - Registro, recuperación de contraseña, solicitudes y permisos](https://github.com/sofia201205/fundacion-sangre-verde/pull/97)
- [PR #100 - Mejoras de registro, navegación por roles y accesibilidad](https://github.com/sofia201205/fundacion-sangre-verde/pull/100)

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


---

## 9. Actualización de evidencias — 9 al 12 de diciembre de 2026

### 9.1. Automatización de permisos y áreas

- Asignación automática de permisos según el rol.
- Asignación obligatoria de áreas a coordinadores y profesionales.
- Creación automática del vínculo profesional.
- Retiro de permisos anteriores al cambiar de rol.
- Conservación de la contraseña al editar usuarios.
- Incorporación de cinco pruebas automatizadas adicionales.

Pull Request: [#112](https://github.com/sofia201205/fundacion-sangre-verde/pull/112).

### 9.2. Seguridad y despliegue

- Configuración de variables de entorno.
- Protección del archivo .env y archivos privados.
- Configuración de DEBUG=False y ALLOWED_HOSTS.
- Creación de un usuario restringido de PostgreSQL.
- Eliminación de la exposición externa del puerto de PostgreSQL.
- Separación del servicio de aplicación y mantenimiento.
- Incorporación de WhiteNoise.
- Automatización de la inicialización de PostgreSQL.
- Documentación de instalación y actualización mediante Docker.
- Respaldo preventivo de la base de datos antes de modificar su configuración.

Pull Request: [#114](https://github.com/sofia201205/fundacion-sangre-verde/pull/114).

Issue de seguimiento: [#115](https://github.com/sofia201205/fundacion-sangre-verde/issues/115).

### 9.3. Mejoras de usabilidad

Se mejoró el formulario de administración de usuarios considerando las indicaciones de la profesora:

- Selector de roles en español.
- Etiquetas de campos más claras.
- Campos dinámicos según el rol seleccionado.
- Ocultamiento de campos innecesarios.
- Instrucciones para crear y conservar contraseñas.
- Validación visual de los cuatro roles desde el navegador.

### 9.4. Resultados de pruebas

| Fecha | Comprobación | Resultado |
|---|---|---|
| 11/12/2026 | Pruebas del módulo de usuarios | 14/14 aprobadas |
| 11/12/2026 | Pruebas generales del PR #112 | 83/83 aprobadas |
| 11/12/2026 | Pruebas generales del PR #114 | 78/78 aprobadas |
| 11/12/2026 | Inicialización de PostgreSQL desde cero | Exitosa |
| 11/12/2026 | Migraciones en base de datos independiente | Exitosas |
| 11/12/2026 | Carga de roles iniciales | 4 roles |
| 12/12/2026 | Compatibilidad entre seguridad y permisos | 83/83 aprobadas |
| 12/12/2026 | Creación de coordinador con PostgreSQL restringido | Exitosa |
| 12/12/2026 | Cambio de coordinador a profesional | Exitoso |
| 12/12/2026 | Acceso al módulo sin sesión | Redirección al login |
| 12/12/2026 | Acceso al módulo como coordinador | Acceso denegado |
| 12/12/2026 | Campos dinámicos según rol | 4 roles verificados |
| 12/12/2026 | Pruebas posteriores a mejoras de usabilidad | 83/83 aprobadas |

Los resultados de ejecución se encuentran registrados en los Pull Requests #112 y #114.

Las pruebas funcionales de creación y cambio de rol se realizaron sobre una base de datos independiente, utilizando el usuario restringido de PostgreSQL y revirtiendo los datos temporales.

### 9.5. Commits relevantes

| Commit | Fecha | Descripción |
|---|---|---|
| 4201c67 | 09/12/2026 | Corrección de pruebas de navegación y permisos |
| c3ad819 | 10/12/2026 | Automatización de permisos y áreas |
| ba056ba | 11/12/2026 | Pruebas de permisos y cambios de roles |
| 4509831 | 11/12/2026 | Seguridad y despliegue con Docker |
| 384a244 | 11/12/2026 | Integración del PR #114 |
| 468d225 | 12/12/2026 | Actualización de la rama de permisos con main |
| 3b31673 | 12/12/2026 | Mejoras de usabilidad del formulario de usuarios |

### 9.6. Contribución individual y trabajo colaborativo

Criterio A2:

- Contribuciones técnicas registradas en siete días diferentes durante diciembre.
- Diez commits individuales, excluyendo fusiones, integrados en main durante cinco días diferentes al momento de la revisión.
- Trabajo mediante ramas individuales y Pull Requests.
- Trazabilidad mediante commits, issues y registros de pruebas.

Criterio A3:

- Desarrollo de funcionalidades propias.
- Revisión e integración de contribuciones del equipo.
- Revisión formal y aprobación del [PR #105 de Javiera](https://github.com/sofia201205/fundacion-sangre-verde/pull/105).
- Ejecución de pruebas cruzadas.
- Coordinación de responsables y seguimiento de tareas.
- Documentación técnica y registro de evidencias.

La distribución de commits del equipo presenta diferencias importantes. El conteo de commits incluye diferentes tipos de aportes y no representa por sí solo la totalidad del trabajo realizado por cada integrante.

### 9.7. Gestión como Scrum Master

- Seguimiento de Pull Requests pendientes.
- Supervisión de ramas y avances del equipo.
- Registro del error de calendario en el issue #113.
- Registro de seguridad y despliegue en el issue #115.
- Comunicación al equipo sobre los cambios de configuración de Docker.
- Coordinación de revisiones independientes.
- Revisión de los criterios de evaluación de la entrega final.

### 9.8. Estado y pendientes

- PR #112: implementación y pruebas realizadas. Pendiente de revisión independiente de Paula.
- PR #114: integrado en main antes de completar la revisión cruzada. Situación documentada en GitHub.
- Issue #115: pendiente de validación independiente y observaciones de Javiera.
- Protección automática de main: no disponible para el repositorio privado con el plan actual de GitHub.
- Mantener el procedimiento de revisión antes de integrar nuevos cambios.
- Completar las comprobaciones finales de la entrega.

Las evidencias corresponden a las pruebas efectivamente realizadas. No constituyen una auditoría integral de seguridad ni una certificación de despliegue en producción.


---

## 10. Actualización de evidencias — 12 y 13 de diciembre de 2026

### 10.1. Finalización de permisos y administración de usuarios

- Revisión independiente del PR #112 por Paula.
- Incorporación de una prueba automatizada adicional para verificar la pérdida de acceso profesional después de un cambio de rol.
- Validación del bloqueo de acceso a solicitudes asignadas, historial de atenciones y disponibilidad.
- Aprobación formal e integración del PR #112 en main.
- Ejecución exitosa de 84 pruebas automatizadas.

Commit relevante: `10a6fd2`.

### 10.2. Seguridad y despliegue

A partir de la revisión independiente realizada por Javiera, se implementaron las siguientes correcciones:

- Incorporación de instrucciones de instalación para CMD.
- Corrección del comando de comprobación de PostgreSQL.
- Aislamiento de las imágenes Docker por proyecto.
- Eliminación de la advertencia del directorio staticfiles.
- Actualización de la documentación de instalación.

Las correcciones fueron revisadas y aprobadas formalmente por Javiera mediante el PR #117.

El 13 de diciembre se integró este PR en main y se verificó nuevamente el funcionamiento de las pruebas automatizadas.

Commit de implementación: `2d168f5`.

Commit de integración: `1b2f119`.

### 10.3. Resultados de las validaciones

| Fecha | Comprobación | Resultado |
|---|---|---|
| 12/12/2026 | Prueba adicional de cambio de rol | 1/1 aprobada |
| 12/12/2026 | Pruebas generales del PR #112 | 84/84 aprobadas |
| 12/12/2026 | Pruebas del PR #117 | 78/78 aprobadas sin advertencia de staticfiles |
| 13/12/2026 | Pruebas de la rama del PR #118 | 78/78 aprobadas |
| 13/12/2026 | Migraciones del PR #118 | Sin cambios detectados |
| 13/12/2026 | Construcción de Docker desde main | Exitosa |
| 13/12/2026 | Pruebas generales posteriores a la integración del PR #117 | 84/84 aprobadas |
| 13/12/2026 | System check de Django | Sin problemas detectados |
| 13/12/2026 | Estado del repositorio local | Limpio y sincronizado |

La ejecución de las 84 pruebas del 13 de diciembre tuvo una duración de 68,490 segundos y no presentó la advertencia de staticfiles.

### 10.4. Revisión cruzada y gestión como Scrum Master

- Cierre justificado del PR #81 de Paula, previa confirmación de que sus funcionalidades fueron reemplazadas por implementaciones posteriores.
- Comparación del PR #92 de Stefania con el formulario actualmente integrado.
- Revisión formal del PR #118 de Mariana, incluyendo código, pruebas automatizadas, permisos, permutas, datos bancarios y DER.
- Registro de una solicitud formal de cambios en el PR #118.
- Revisión preliminar de los nuevos commits de Javiera relacionados con la reserva y confirmación de atenciones.
- Comprobación de la eliminación de la actualización automática de atenciones pasadas como realizadas en la migración 0013.
- Comunicación de observaciones y seguimiento de las responsabilidades del equipo.
- Solicitud de seguimiento de las evidencias de respaldo y recuperación de la base de datos correspondientes al criterio A8.

### 10.5. Trazabilidad de las actividades

| Referencia | Actividad | Estado al 13/12/2026 |
|---|---|---|
| [PR #81](https://github.com/sofia201205/fundacion-sangre-verde/pull/81) | Revisión de implementación anterior | Cerrado sin merge |
| [PR #92](https://github.com/sofia201205/fundacion-sangre-verde/pull/92) | Comparación de formularios | Pendiente de confirmación |
| [PR #112](https://github.com/sofia201205/fundacion-sangre-verde/pull/112) | Permisos y administración de usuarios | Aprobado e integrado |
| [Issue #113](https://github.com/sofia201205/fundacion-sangre-verde/issues/113) | Visualización de citas en el panel del coordinador | Pendiente de validación |
| [PR #114](https://github.com/sofia201205/fundacion-sangre-verde/pull/114) | Seguridad y despliegue | Integrado y validado independientemente |
| [Issue #115](https://github.com/sofia201205/fundacion-sangre-verde/issues/115) | Seguridad y validación del despliegue | Cerrado como completado |
| [PR #116](https://github.com/sofia201205/fundacion-sangre-verde/pull/116) | Actualización de evidencias individuales | Aprobado e integrado |
| [PR #117](https://github.com/sofia201205/fundacion-sangre-verde/pull/117) | Correcciones de despliegue | Aprobado e integrado |
| [PR #118](https://github.com/sofia201205/fundacion-sangre-verde/pull/118) | Revisión de aportes, permutas y DER | Cambios solicitados |

### 10.6. Estado y pendientes

El issue #115 fue cerrado después de completar sus 15 criterios de aceptación originales, registrar la revisión independiente e integrar las correcciones correspondientes. El tablero del proyecto actualizó automáticamente su estado a Done.

Continúan pendientes:

- Correcciones y nueva revisión del PR #118.
- Validación funcional del calendario y del issue #113.
- Confirmación del cierre del PR #92.
- Evidencias de respaldo y restauración correspondientes al criterio A8.
- Integración y validación general de las contribuciones finales del equipo.
- Identificación de la versión final mediante una etiqueta o release.
- Confirmación de la entrega del manual y validación del cliente.

La revisión preliminar de la rama de Javiera no incluyó la ejecución de sus nuevas pruebas automatizadas.

Los resultados documentados corresponden a las comprobaciones efectivamente realizadas hasta el momento y no constituyen una certificación integral de seguridad ni de despliegue en producción.
