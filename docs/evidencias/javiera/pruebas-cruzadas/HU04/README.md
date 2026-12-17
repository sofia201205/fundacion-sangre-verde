# Pruebas cruzadas – HU04 Consultar y revisar solicitudes recibidas

| Campo | Detalle |
|---|---|
| Historia de usuario | [HU04 #11](https://github.com/sofia201205/fundacion-sangre-verde/issues/11) |
| Responsable de la implementación | Paula Orrego (PAU01 #44, PAU02 #45, PR #121) |
| Responsable de las pruebas | Javiera Paz |
| Tipo de prueba | Prueba funcional de usuario, realizada por una integrante que no programó la historia |
| Ambiente | Local, Docker y PostgreSQL, rama `main` actualizada el 16/12/2026 |
| Fecha de ejecución | 16/12/2026 |

## Requerimientos y criterios de aceptación

| Requerimiento | Criterio de aceptación |
|---|---|
| RF06 | El administrador general puede consultar solicitudes de todas las áreas. |
| RF07 | El coordinador solo puede consultar las solicitudes de su área. |
| RF06, RF07 | Los listados muestran identificador, fecha, beneficiario y estado. |
| RF08 | Los usuarios autorizados pueden revisar los antecedentes y documentos adjuntos de forma protegida. |
| RF08 | La consulta no modifica automáticamente el estado de la solicitud. |

## Datos de prueba

Todas las cuentas, áreas y solicitudes son ficticias y se crearon solo para estas pruebas, en el entorno local.

| Dato | Descripción |
|---|---|
| Administrador | Cuenta de administración del entorno local (superusuario). |
| Coordinador A | Cuenta con rol «Coordinador de área», asignada al «Área A (FICTICIA - HU04)». |
| Profesional | Cuenta con rol «Profesional», sin permisos de coordinación. |
| Solicitud #4 (S1) | Área A, con el documento adjunto «Documento ficticio S1.pdf». |
| Solicitud #5 (S2) | Área B, con el documento adjunto «Documento ficticio S2.pdf». |

## Casos de prueba

| ID | Criterio | Pasos | Resultado esperado | Resultado obtenido | Estado | Evidencia |
|---|---|---|---|---|---|---|
| CP-04-01 | RF06 | Iniciar sesión como administrador y abrir `/solicitudes/coordinador/`. | Se muestran solicitudes de distintas áreas, incluidas la #4 y la #5. | Se listan 5 solicitudes de distintas áreas, entre ellas la #4 (Área A) y la #5 (Área B). | Aprobado | [01](01_admin_ve_todas_las_areas.png) |
| CP-04-02 | RF07 | Iniciar sesión como coordinador A y abrir `/solicitudes/coordinador/`. | Se muestra la #4. La #5 no aparece. | Total de solicitudes: 1. Solo aparece la #4 del Área A. | Aprobado | [02](02_coordinador_ve_solo_su_area.png) |
| CP-04-03 | Columnas del listado | Revisar las columnas del listado anterior. | Se ven el identificador, la fecha de solicitud, el beneficiario y el estado. | Se muestran Solicitud (#4), Beneficiario, Fecha de solicitud (16/12/2026 22:31) y Estado (Recibida). | Aprobado | [02](02_coordinador_ve_solo_su_area.png) |
| CP-04-04 | RF08 | Como coordinador A, abrir el detalle de la #4. | Se ven los antecedentes de la solicitud y la sección «Documentos adjuntos». | Se muestran información, motivo, antecedentes y «Documentos adjuntos» con el botón «Descargar». | Aprobado | [03a](03a_coordinador_detalle.png), [03b](03b_coordinador_documentos.png) |
| CP-04-05 | RF08 | Como coordinador A, descargar el documento de la #4. | El documento se descarga correctamente. | Se descarga `documento_ficticio_s1.pdf`. | Aprobado | [04](04_coordinador_descarga_documento.png) |
| CP-04-06 | RF07 y RF08 | Como coordinador A, escribir `/solicitudes/5/` en el navegador. | Error 404; no se ven datos de la #5. | Página 404: «No se encontró ningún solicitud coincidente con la consulta». | Aprobado | [05](05_coordinador_sin_acceso_otra_area.png) |
| CP-04-07 | RF08 | Como coordinador A, escribir `/solicitudes/5/documentos/2/descargar/`. | Error 404; el archivo no se descarga. | Página 404 y no se descarga ningún archivo. | Aprobado | [06](06_coordinador_sin_descarga_otra_area.png) |
| CP-04-08 | Acceso protegido | Iniciar sesión como profesional y escribir `/solicitudes/coordinador/`. | El menú no muestra opciones de coordinación y el acceso directo es denegado (403). | El menú solo muestra sus solicitudes asignadas e historial. Al escribir la dirección: «Acceso restringido – Error 403». | Aprobado | [07a](07a_profesional_sin_menu_coordinacion.png), [07b](07b_profesional_sin_acceso.png) |
| CP-04-09 | Acceso protegido | Sin iniciar sesión, abrir `/solicitudes/coordinador/`. | Se redirige a la página de inicio de sesión. | Redirige a `/solicitudes/ingresar/?next=/solicitudes/coordinador/`. | Aprobado | [08](08_visitante_redirigido.png) |
| CP-04-10 | Estado sin cambios | Como coordinador A, revisar el estado de la #4, abrir su detalle, descargar el documento y volver al listado. | El estado se mantiene igual. | La #4 sigue en «Recibida». El detalle indica que consultar y descargar no modifica el estado. | Aprobado | [03c](03c_coordinador_estado_sin_cambios.png), [09](09_estado_sin_cambios.png) |

## Resultado

| Total de casos | Aprobados | Rechazados |
|---|---|---|
| 10 | 10 | 0 |

**Conclusión:** la HU04 cumple sus cinco criterios de aceptación. El administrador consulta solicitudes de todas las áreas, el coordinador solo las de su área, los listados muestran los datos requeridos, los documentos se revisan y descargan de forma protegida, y la consulta no modifica el estado de la solicitud.

**Observaciones:**

1. Las páginas 404 de las evidencias 05 y 06 muestran el detalle técnico de Django porque el entorno local tiene `DEBUG = True`. Con `DEBUG = False`, el sistema muestra la página de error estándar. No corresponde a un error de la historia.
2. El caso CP-04-01 se ejecutó con la cuenta de superusuario del entorno local, que tiene el mismo acceso que un administrador general.
3. En el entorno de prueba estaban pendientes las migraciones 0016 y 0017 (restricciones de RUT de beneficiarios), que no intervienen en esta historia.
