# HU07 – Consultar solicitudes asignadas y contactar al solicitante

Requerimientos funcionales asociados: RF11 y RF12.
Prioridad: Alta.
Objetivo de la prueba: Verificar que el profesional pueda consultar únicamente sus solicitudes asignadas y los datos de contacto de los solicitantes.

Estado de la historia de usuario: Implementada.
Observaciones: Todas las pruebas fueron satisfactorias. Las solicitudes se ordenan por lo que el profesional debe hacer: primero las atenciones por confirmar, después las agendadas y al final las que esperan que el solicitante reserve su hora. El correo y el teléfono del solicitante se pueden seleccionar para abrir el correo o realizar una llamada.

Evidencias de las pruebas funcionales:

Evidencia 1. Listado de solicitudes asignadas

![Captura 1](captura_01.png)

Se inició sesión con una cuenta de profesional. El sistema mostró solo las solicitudes asignadas a ese profesional, agrupadas en «Por confirmar», «Agendadas» (indicando si la atención es hoy o mañana) y «Esperando reserva». Cada solicitud muestra su número, el área, el beneficiario y, si tiene, la fecha y hora de la atención. El motivo de la consulta no aparece en el listado porque es un dato confidencial.

Resultado: Aprobado.

Evidencia 2. Consulta de datos de contacto

![Captura 2](captura_02.png)

Se seleccionó «Ver detalle» en una solicitud asignada. El sistema mostró el resumen de la solicitud, el motivo y los antecedentes marcados como información confidencial, la atención agendada y los datos de contacto del solicitante (nombre, correo, teléfono y ciudad), con los botones «Enviar correo» y «Llamar».

Resultado: Aprobado.

Evidencia 3. Restricción de acceso a solicitudes de otros profesionales

![Captura 3](captura_03.png)

Se intentó abrir directamente, desde la barra de direcciones, una solicitud asignada a otro profesional. El sistema no mostró la información y respondió que la página no existe para ese usuario.

Resultado: Aprobado.
