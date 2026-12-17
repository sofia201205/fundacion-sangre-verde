# Trazabilidad B2 – Historias de usuario

**Proyecto:** Sistema de Gestión Fundación Sangre Verde  
**Responsable de consolidación:** Paula Orrego  
**Fecha:** 16/12/2026

## 1\. Objetivo

Consolidar el estado de las 18 historias de usuario del proyecto,
indicando su resultado, los motivos de su clasificación y las
evidencias disponibles para respaldar cada validación.

La clasificación distingue entre funcionalidades implementadas,
validadas, parcialmente validadas y pendientes de validación.

## 2\. Matriz de trazabilidad de historias de usuario

|HU|Funcionalidad|Estado|Motivo|Evidencia|
|-|-|-|-|-|
|HU01|Registro e inicio de sesión|Parcialmente validada|Se comprobó el bloqueo de cuentas pendientes, pero falta verificar el registro público de beneficiarios.|[HU01](historias_usuario/HU01/README.md)|
|HU02|Consultar y actualizar datos personales|Validación bloqueada|La validación documentada no pudo completarse. Su implementación corresponde a otra integrante.|[HU02](historias_usuario/HU02/README.md)|
|HU03|Solicitar atención a la Fundación|Validada con pendientes|Se comprobaron las solicitudes para titulares y familiares, la validación de documentos y la generación de comprobantes. Las cuatro áreas oficiales fueron confirmadas con el cliente y configuradas localmente. Queda pendiente coordinar y verificar su disponibilidad en los distintos entornos de integración.|[HU03](historias_usuario/HU03/README.md)|
|HU04|Consultar y revisar solicitudes|Validada|Se comprobaron permisos por área, consulta de antecedentes, documentos y conservación del estado.|[HU04](historias_usuario/HU04/README.md)|
|HU05|Evaluar solicitudes y comunicar estados|Validada con pendiente de integración|Se comprobaron aprobaciones, rechazos y notificaciones internas y automatizadas. Falta verificar recepción mediante SMTP institucional.|[HU05](historias_usuario/HU05/README.md)|
|HU06|Asignar solicitudes a profesionales|Validada|Se comprobó la asignación, selección de profesionales y visualización de solicitudes en el perfil profesional.|[HU06](historias_usuario/HU06/README.md)|
|HU07|Consultar solicitudes asignadas y contactar al solicitante|Implementada|El documento registra la implementación. Se conserva la evidencia disponible sin atribuir pruebas adicionales no documentadas.|[HU07](historias_usuario/HU07/README.md)|
|HU08|Registrar y consultar atenciones realizadas|Implementada|El documento registra la implementación. Se conserva la evidencia disponible sin atribuir pruebas adicionales no documentadas.|[HU08](historias_usuario/HU08/README.md)|
|HU09|Administrar cuentas y controlar accesos|Parcialmente validada|Se comprobaron restricciones de roles, pero falta completar la validación de solicitudes según el área.|[HU09](historias_usuario/HU09/README.md)|
|HU10|Presentar postulación de voluntariado|Parcialmente validada|Se comprobó el registro de la postulación y documentos. Falta verificar apertura de archivos y obligatoriedad documental.|[HU10](historias_usuario/HU10/README.md)|
|HU11|Revisar y evaluar postulaciones de voluntariado|Parcialmente validada|Se comprobó la evaluación administrativa, pero el estado de la postulación no se actualizó correctamente tras el rechazo.|[HU11](historias_usuario/HU11/README.md)|
|HU12|Consultar información para realizar aportes|Realizada|Se comprobó la consulta y copia de datos bancarios. Falta sustituir los datos provisionales por los oficiales. Evidencia grupal.|[HU12](historias_usuario/HU12/README.md)|
|HU13|Gestionar recordatorios de aportes mensuales|Parcialmente validada|Se comprobó el registro de aportantes y validación de correo. Falta verificar recordatorios y cancelación de suscripción.|[HU13](historias_usuario/HU13/README.md)|
|HU14|Registrar y revisar solicitudes de permuta|Parcialmente validada|Se comprobó el registro y revisión administrativa. Faltan pruebas de permisos, documentos, notificaciones y nuevo envío tras rechazo.|[HU14](historias_usuario/HU14/README.md)|
|HU15|Consultar y encontrar permutas compatibles|Parcialmente validada|Se comprobó la consulta de solicitudes aprobadas, pero falta validar coincidencias automáticas, contacto y notificaciones.|[HU15](historias_usuario/HU15/README.md)|
|HU16|Consultar información pública de la Fundación|Parcialmente validada|Se comprobó el acceso a información general y noticias. Faltan publicaciones y validaciones de búsqueda e información institucional.|[HU16](historias_usuario/HU16/README.md)|
|HU17|Actualizar y gestionar contenido institucional|Pendiente de validación funcional|No se ha acreditado la validación de aprobación administrativa y publicación de contenidos.|[HU17](historias_usuario/HU17/README.md)|
|HU18|Consultar indicadores y generar reportes|Pendiente de validación funcional|Falta verificar actualización automática de indicadores y acceso según el rol.|[HU18](historias_usuario/HU18/README.md)|

## 3\. Resumen de estados

|Clasificación|Cantidad|
|-|-:|
|Validada|2|
|Validada con pendientes|2|
|Parcialmente validada|8|
|Implementada|2|
|Realizada|1|
|Pendiente de validación funcional|2|
|Validación bloqueada|1|
|**Total**|**18**|

## 4\. Consideraciones sobre las evidencias

Las evidencias individuales se encuentran en los README
de cada historia de usuario y sus respectivas carpetas.

Se conservan los resultados de pruebas iniciales como
antecedentes históricos y se consideran las actualizaciones
posteriores documentadas.

La HU12 corresponde a evidencia grupal cuya ejecución
individual fue realizada por otra integrante.

La cantidad de pruebas automatizadas aprobadas no implica
que todos los criterios funcionales de las 18 historias
se encuentren validados.

## 5\. Pendientes identificados

* Completar las validaciones funcionales de las HU parcialmente validadas.
* Confirmar la disponibilidad de las áreas oficiales de atención.
* Verificar la recepción de correos mediante SMTP institucional.
* Resolver las incidencias documentadas en las postulaciones de voluntariado.
* Confirmar el funcionamiento de recordatorios y cancelaciones.
* Completar las validaciones del banco de permutas y coincidencias.
* Verificar la gestión de publicaciones e indicadores.
* Coordinar las validaciones pendientes con las responsables de cada módulo.

## 6\. Referencia de pruebas generales

La documentación individual registra una ejecución de
252 pruebas automatizadas aprobadas, sin fallos ni errores,
en el entorno local de integración, según el registro
actualizado al 15/12/2026.

Referencia: historias\_usuario/README.md.

Este resultado corresponde a las pruebas automatizadas
documentadas y no sustituye la validación funcional
individual de cada historia.

## 7\. Estado de la consolidación

Documento elaborado para revisión conjunta y coordinación
del cierre de las 18 historias de usuario de B2.

