# HU07 – Consultar solicitudes asignadas y contactar al solicitante

Requerimientos funcionales asociados: RF11 y RF12.
Prioridad: Alta.
Objetivo de la prueba: Verificar que el profesional pueda consultar únicamente sus solicitudes asignadas y los datos de contacto de los solicitantes.

Estado de la historia de usuario: Implementada.
Observaciones: Todas las pruebas fueron satisfactorias. El correo y el teléfono del solicitante se pueden seleccionar para abrir el correo o realizar una llamada.

Evidencias de las pruebas funcionales:

Evidencia 1. Listado solicitudes asignadas

![Captura 1](captura_01.png)

Se inició sesión con una cuenta de profesional. El sistema mostró solo las solicitudes asignadas a ese profesional, con el número de solicitud, la fecha de recepción, el área, el beneficiario, el motivo y el estado.

Resultado: Aprobado.

Evidencia 2. Consulta de datos de contacto

Se seleccionó “Ver detalle” en una solicitud asignada. El sistema mostró el resumen de la solicitud y los datos de contacto del solicitante (nombre, correo y teléfono).

![Captura 2](captura_02.png)

Resultado: Aprobado.

Evidencia 3. Restricción de acceso a solicitudes de otros profesionales

Se intentó abrir directamente, desde la barra de direcciones, una solicitud asignada a otro profesional. El sistema no mostró la información y respondió que la página no existe para ese usuario.

![Captura 3](captura_03.png)
