# Trazabilidad B2 – Historias de usuario



**Proyecto:** Sistema de Gestión Fundación Sangre Verde

**Responsable:** Paula Orrego

**Fecha:** 16/12/2026



## 1. Matriz de trazabilidad de historias de usuario



| HU | Funcionalidad | Estado | Motivo de clasificación | Evidencia |
|---|---|---|---|---|
| HU01 | Registro e inicio de sesión | Cumplida | PR #141 integrado. TICAR y cédula obligatorios, validación de archivos y protección de descargas. Seis pruebas automatizadas y registro verificado en navegador. | [HU01](historias_usuario/HU01/README.md) |
| HU02 | Consultar y actualizar datos personales | Cumplida | PR #131 integrado. Formulario de perfil actualizado, seis pruebas incorporadas y suite completa con 290 pruebas aprobadas. | PR #131 |
| HU03 | Solicitar atención a la Fundación | Cumplida con pendiente externo | PR #142 integrado. TICAR y carnet obligatorios. Pendiente coordinar y verificar la disponibilidad de las cuatro áreas oficiales en los entornos de integración. | [HU03](historias_usuario/HU03/README.md) |
| HU04 | Consultar y revisar solicitudes | Cumplida | Se validaron permisos por área, consulta de antecedentes, protección de documentos y conservación del estado. | [HU04](historias_usuario/HU04/README.md) |
| HU05 | Evaluar solicitudes y comunicar estados | Cumplida con pendiente externo | Se comprobaron aprobaciones, rechazos y generación de notificaciones internas y correos. Queda pendiente la recepción efectiva mediante SMTP institucional. | [HU05](historias_usuario/HU05/README.md) |
| HU06 | Asignar solicitudes a profesionales | Cumplida | Se comprobó la asignación, selección de profesionales y visualización de solicitudes en el perfil profesional. | [HU06](historias_usuario/HU06/README.md) |
| HU07 | Consultar solicitudes asignadas y contactar al solicitante | Parcial | La documentación registra la implementación. Falta acreditar una validación funcional completa en esta consolidación. | [HU07](historias_usuario/HU07/README.md) |
| HU08 | Registrar y consultar atenciones realizadas | Parcial | La documentación registra la implementación. Falta acreditar una validación funcional completa en esta consolidación. | [HU08](historias_usuario/HU08/README.md) |
| HU09 | Administrar cuentas y controlar accesos | Parcial | Se comprobaron restricciones de roles, pero falta completar la validación de solicitudes según el área. | [HU09](historias_usuario/HU09/README.md) |
| HU10 | Presentar postulación de voluntariado | Parcial | Se comprobó el registro de la postulación y sus documentos. Falta verificar la apertura individual de archivos y la obligatoriedad documental. | [HU10](historias_usuario/HU10/README.md) |
| HU11 | Revisar y evaluar postulaciones de voluntariado | Parcial | Se comprobó la evaluación administrativa, pero falta resolver y validar la actualización del estado después del rechazo. | [HU11](historias_usuario/HU11/README.md) |
| HU12 | Consultar información para realizar aportes | Cumplida | PR #143 integrado. Los datos bancarios oficiales se cargan desde el administrador y se dispone de configuración para su visualización pública. | PR #143 |
| HU13 | Gestionar recordatorios de aportes mensuales | Parcial | Se comprobó el registro de aportantes y la validación de correo. Falta verificar recordatorios mensuales y cancelación de suscripciones. | [HU13](historias_usuario/HU13/README.md) |
| HU14 | Registrar y revisar solicitudes de permuta | Parcial | PR #143 integrado. Se incorporaron validaciones de archivos TICAR, permisos de revisión y descarga, motivos de rechazo, concurrencia y prevención de aprobaciones y correos duplicados. Faltan validar algunos escenarios del flujo completo y la entrega real de correos. | [HU14](historias_usuario/HU14/README.md) |
| HU15 | Consultar y encontrar permutas compatibles | Parcial | PR #143 incorporó mejoras de seguridad y validaciones del módulo de permutas. Sigue pendiente acreditar la detección automática de coincidencias, el contacto entre funcionarios y las notificaciones correspondientes. | [HU15](historias_usuario/HU15/README.md) |
| HU16 | Consultar información pública de la Fundación | Parcial | PR #140 integrado. Se incorporaron restricciones de acceso a la gestión de información institucional y permisos para administradores. Falta completar la validación del contenido público. | PR #140 |
| HU17 | Actualizar y gestionar contenido institucional | Parcial | PR #140 integrado. Se incorporaron permisos para gestionar publicaciones y proteger las operaciones administrativas. Falta validar el flujo completo de revisión y visualización pública de actualizaciones. | [HU17](historias_usuario/HU17/README.md) |
| HU18 | Consultar indicadores y generar reportes | No incluida | No se acreditó la validación funcional de actualización automática de indicadores ni del acceso según el rol del usuario en esta entrega. | [HU18](historias_usuario/HU18/README.md) |

## 2. Resumen de estados



|Estado|Cantidad|
|-|-:|
|Cumplida|5|
|Cumplida con pendiente externo|2|
|Parcial|10|
|No incluida|1|
|**Total**|**18**|

## 3. Integraciones consideradas



|PR|Historias|Cambio integrado|
|-|-|-|
|#131|HU02|Formulario de perfil y seis pruebas.|
|#141|HU01|Documentos TICAR y cédula obligatorios en registro.|
|#142|HU03|TICAR y carnet obligatorios en solicitudes.|
|#143|HU12, HU14, HU15|Configuración de aportes y mejoras de seguridad y permutas.|
|#140|HU16, HU17|Protección de permisos de información institucional y publicaciones.|



## 4. Pruebas generales



|Indicador|Resultado|
|-|-|
|Regresión final del 16/12|Pendiente de ejecución y confirmación|
|Cantidad de pruebas finales|Se actualizará con la regresión final|
|Responsable de confirmar resultado|Coordinación del proyecto|



## 5. Pendientes



* Coordinar disponibilidad de las cuatro áreas oficiales.
* Verificar recepción efectiva de correos mediante SMTP institucional.
* Completar pruebas pendientes de voluntariado.
* Validar recordatorios y cancelaciones de aportes.
* Completar validaciones de permutas y coincidencias automáticas.
* Completar pruebas funcionales de publicaciones institucionales.
* Definir y validar el alcance de indicadores y reportes.
* Incorporar el resultado de la regresión final del 16/12.
* Solicitar la visión institucional a los contactos telefónicos proporcionados por Don Andrés.
* Enviar el manual de uso y las instrucciones de respaldo y recuperación de la base de datos al correo de la Fundación, con copia a Don Andrés.



## 6. Consideraciones



La HU12 corresponde a evidencia grupal realizada por otra integrante.



Las pruebas automatizadas no sustituyen la validación funcional individual de los criterios de aceptación.



Los enlaces de evidencia corresponden a los README individuales de cada historia de usuario.



## 7. Estado de la consolidación



Documento actualizado para revisión conjunta de Paula y Belén, considerando las integraciones realizadas durante el 16/12/2026.



Pendiente de incorporar el resultado de la regresión final y recibir aprobación de la coordinación antes de su integración definitiva en main.



## 8. Confirmación de antecedentes del cliente



- **Contacto:** Don Andrés Bianchetti.

- **Fecha:** 16/12/2026.

- **Medio:** Comunicación por WhatsApp.

- **Evidencia:** `comunicaciones/cliente/confirmacion_cliente_documentos_vision_manual_respaldo_16-12-2026.webp`.



### Acuerdos confirmados



1. **Registro de cuentas:** Se confirmó que los funcionarios activos, en retiro y familiares deben adjuntar TICAR y cédula de identidad. Para familiares corresponde la TICAR del funcionario con quien mantienen el vínculo.



2. **Solicitudes de atención:** Se confirmó que deben adjuntarse TICAR y carnet de identidad.



3. **Visión institucional:** El cliente indicó que existe una visión institucional, pero debe solicitarse a los contactos telefónicos que proporcionó.



4. **Manual y respaldos:** El manual de uso y las instrucciones de respaldo y recuperación de la base de datos deben enviarse al correo de la Fundación, con copia a don Andrés.



- **Estado:** Confirmación del cliente recibida. Pendiente gestionar la solicitud de visión institucional y realizar el envío del manual y las instrucciones de respaldo.
