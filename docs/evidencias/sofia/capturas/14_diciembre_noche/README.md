# Evidencias individuales — Sofía Parra

## 14 de diciembre de 2026 — Bloque nocturno

Bloque de trabajo programado: 22:45 a 23:45.

## 1. Evidencias técnicas

| Archivo | Descripción |
|---|---|
| 01_revision_PR121.png | Revisión independiente del módulo de solicitudes. |
| 02_revision_PR118.png | Revisión técnica de donaciones y permutas. |
| 03_revision_PR122.png | Tercera revisión del procedimiento de respaldo A8. |
| 04_aprobacion_PR125.png | Aprobación independiente de Belén. |
| 05_integracion_PR125.png | Integración de las evidencias de la tarde en main. |
| 06_regresion_PR124.png | Registro de resultados de las pruebas de regresión SMTP en GitHub. |

## 2. Investigación de la HU02 — RF19

Se revisaron las rutas, vistas y antecedentes históricos del repositorio.

Se identificaron los commits 5a094ec y 3412320 de la rama feature/registro-reportes.

Las pantallas de perfil y edición de datos personales estaban desarrolladas visualmente, pero no incorporaban la consulta ni el guardado efectivo de datos personales.

Se comunicaron los resultados a la responsable de la funcionalidad, solicitando completar su implementación desde una rama actualizada, respetando los permisos y la privacidad del solicitante.

## 3. Validación independiente del PR #121

Commit revisado: 103d5aa.

| Comprobación | Resultado |
|---|---|
| Construcción Docker aislada | Exitosa |
| Migración 0012 de beneficiarios | OK |
| Migración 0015 de unión | OK |
| Pruebas automatizadas | 195/195 |
| Tiempo de ejecución | 150,944 segundos |
| Django system check | 0 problemas |

Se revisaron las validaciones de beneficiarios, la protección del comprobante HU03 y las notificaciones de la HU05.

Se identificó un riesgo de duplicación de beneficiarios ante solicitudes simultáneas debido a la ausencia de restricciones de unicidad.

Se registró la solicitud de cambios en GitHub y se comunicó la observación a Paula.

## 4. Revisión técnica del PR #118

Commit revisado: 7c82fea.

Observaciones principales:

- Indentación incorrecta de la clase Meta.
- Eliminación de la restricción de unicidad de coincidencias.
- Riesgos de concurrencia desde Django Admin.
- Envío de notificaciones antes de confirmar definitivamente las transacciones.
- Validación de permisos y almacenamiento privado.
- Prevención de recordatorios simultáneos.
- Validación completa de la configuración bancaria.
- Coordinación de SITE_URL y SMTP.

Se registró una solicitud de cambios. Esta versión fue revisada mediante lectura de código, sin ejecución independiente de sus pruebas.

## 5. Revisión técnica del PR #122 — A8

Commit revisado: ad07e57.

Se reconocieron las mejoras en el control de errores de PowerShell.

Permanecen pendientes:

- Verificación integral del respaldo preventivo.
- Validación de archivos comprimidos antes de reemplazar documentos.
- Aislamiento de la base de datos y los archivos.
- Control del reinicio de Django ante errores.
- Correcciones equivalentes en Bash.
- Pruebas de recuperación y escenarios de fallo.

No se ejecutaron los scripts de restauración de esta versión debido a los riesgos identificados.

## 6. Pruebas de regresión del PR #124 — SMTP

Commit validado: 351aba2.

| Comprobación | Resultado |
|---|---|
| Construcción Docker aislada | Exitosa |
| Pruebas automatizadas | 171/171 |
| Tiempo de ejecución | 148,318 segundos |
| Django system check | 0 problemas |
| Modo de correo | Consola |

No se detectaron regresiones mediante la suite existente.

Permanece pendiente la revisión independiente de Javiera, la recepción efectiva de correos y la validación de recuperación de contraseña de extremo a extremo.

## 7. Integración del PR #125

Se comprobó la aprobación independiente de Belén y se integraron las evidencias del bloque de la tarde.

Commit de integración: ea9838d.

## 8. Resumen de pruebas del bloque nocturno

- PR #121: 195 ejecuciones exitosas.
- PR #124: 171 ejecuciones exitosas.
- Total: 366 ejecuciones exitosas.

Las pruebas corresponden a versiones distintas del sistema y se realizaron mediante el servicio maintenance en un entorno Docker aislado. No representan 366 casos de prueba diferentes ni una validación de ambas ramas combinadas.

La base de datos original permaneció sin modificaciones durante estas pruebas.

## 9. Criterios relacionados

A1, A3, A4, A5, A7, A8 y A9.

Los resultados de terminal se documentan mediante transcripciones. No se incorporan conversaciones privadas, credenciales ni respaldos de bases de datos.