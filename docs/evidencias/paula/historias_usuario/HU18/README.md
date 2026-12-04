# HU18 – Consultar indicadores y generar reportes de gestión

RF relacionados: RF42, RF43 y RF44.

Prioridad: Alta y media.

Objetivo: Verificar que el sistema permita consultar indicadores de gestión, visualizar gráficos y generar reportes consolidados de las atenciones realizadas por la Fundación.

Resultados de las pruebas funcionales

| Funcionalidad evaluada | Resultado |
| --- | --- |
| Almacenamiento de registros de atención | Aprobada |
| Consulta de información de las atenciones | Aprobada |
| Indicador de total de atenciones finalizadas | No identificado |
| Reportes consolidados por área, fecha, ciudad y tipo de solicitante | No identificados |
| Descarga de reportes en PDF | No identificada |
| Descarga de reportes en Excel | No identificada |
| Visualización de gráficos por especialidad y período | No identificada |
| Actualización automática de indicadores | Pendiente de verificar |
| Acceso a indicadores según el rol del usuario | Pendiente de verificar |

Estado de la historia de usuario: Pendiente de validación funcional.

Observaciones: Se comprobó que el sistema permite almacenar y consultar registros de atención mediante el panel administrativo de Django. Sin embargo, no se identificaron módulos específicos de indicadores, gráficos, reportes consolidados ni herramientas de exportación en PDF o Excel. Asimismo, en el detalle de la atención no se observó un estado explícito de finalización o validación. Por lo tanto, no fue posible comprobar el cumplimiento de los principales criterios de aceptación de esta historia de usuario en el entorno evaluado.

Evidencias de las pruebas funcionales

Evidencia 1. Revisión de la página principal

Se revisó la página principal de la plataforma utilizando una cuenta de administrador. No se identificó un módulo específico destinado a la consulta de indicadores, estadísticas o generación de reportes de gestión.

Resultado: Pendiente de validación funcional.

![Captura 1](captura_01.png)

Evidencia 2. Revisión del módulo de solicitudes

Se ingresó al módulo de solicitudes de atención y se comprobó que permite consultar los datos y estados de las solicitudes registradas. Sin embargo, no se identificaron herramientas para visualizar indicadores, generar reportes consolidados o exportar información.

Resultado: Pendiente de validación funcional.

![Captura 2](captura_02.png)

Evidencia 3. Registro de atenciones en Django

Se accedió al panel administrativo de Django y se comprobó la existencia de un registro de atención almacenado en el sistema. Sin embargo, no se identificaron herramientas para generar reportes consolidados ni visualizar indicadores de gestión.

Resultado: Parcialmente aprobado.

![Captura 3](captura_03.png)

Evidencia 4. Detalle de la atención registrada

Se revisó el detalle de la atención almacenada en el panel administrativo de Django y se comprobó que contiene información de la solicitud, profesional, beneficiario, fecha, hora y tipo de atención. Sin embargo, no se identificó un estado explícito de finalización o validación que permitiera comprobar el cálculo de los indicadores de gestión.

Resultado: Parcialmente aprobado.

![Captura 4](captura_04.png)

Resumen final de la revisión de historias de usuario

Se realizó la revisión de las 18 historias de usuario de la plataforma Fundación Sangre Verde, considerando sus requerimientos funcionales, criterios de aceptación y evidencias de funcionamiento.

Principales funcionalidades pendientes

| Historia de usuario | Aspectos pendientes de verificar o mejorar |
| --- | --- |
| HU01 | Registro público de usuarios. |
| HU02 | Validación del flujo desde el perfil de beneficiario. |
| HU03 | Validación del proceso desde el perfil de beneficiario. |
| HU04 | Validación de los criterios pendientes identificados durante las pruebas. |
| HU05 | Validación completa del flujo de revisión de solicitudes. |
| HU06 | Visualización de solicitudes asignadas desde el perfil profesional en el entorno evaluado. |
| HU07 | Sin pendientes identificados en las pruebas documentadas. |
| HU08 | Sin pendientes identificados en las pruebas documentadas. |
| HU09 | Validación completa de los accesos y permisos según el rol. |
| HU10 | Validación de documentos obligatorios y apertura de archivos adjuntos. |
| HU11 | Actualización del estado de la postulación y revisión de documentos. |
| HU12 | Funcionalidad realizada. Pendiente reemplazar los datos bancarios provisionales por los oficiales de la Fundación. |
| HU13 | Envío de recordatorios mensuales y cancelación de suscripciones. |
| HU14 | Notificaciones por correo, permisos del funcionario y consulta de documentos adjuntos. |
| HU15 | Detección automática de coincidencias, notificaciones y contacto entre solicitantes. |
| HU16 | Información institucional detallada, buscador, contador de visitas y publicaciones. |
| HU17 | Administración y actualización de contenidos institucionales. |
| HU18 | Indicadores, gráficos, reportes consolidados y exportación en PDF o Excel. |

Conclusión

La revisión de las 18 historias de usuario permitió identificar las funcionalidades operativas, aquellas parcialmente implementadas y los criterios de aceptación que requieren mejoras o pruebas adicionales. Los resultados fueron respaldados mediante evidencias de las pruebas funcionales realizadas, permitiendo conocer el estado de la plataforma y orientar las mejoras pendientes antes de su entrega final.
