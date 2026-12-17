# HU08 – Registrar y consultar atenciones realizadas

Requerimientos funcionales asociados: RF15 y RF16.
Prioridad: Media.
Objetivo de la prueba: Verificar que el profesional pueda registrar si una atención se realizó, registrar atenciones vinculadas a sus solicitudes y consultar su historial.

Estado de la historia de usuario: Implementada.
Observaciones: Todas las pruebas fueron satisfactorias. La hora de atención la reserva el solicitante; después de la fecha, el profesional registra si la atención se realizó o no. El profesional solo agenda una atención cuando la persona no puede reservar por su cuenta.

Evidencias de las pruebas funcionales:

Evidencia 1. Confirmar si la atención se realizó

![Captura 1](captura_01.png)

Se abrió una solicitud cuya fecha de atención ya había pasado. El sistema mostró la atención con el estado «Por confirmar» y la pregunta «¿Se realizó la atención?», con las opciones «Sí, se realizó» y «No se realizó». Al seleccionar «Sí, se realizó» y aceptar el aviso, la atención quedó registrada como realizada y pasó al historial.

Resultado: Aprobado.

Evidencia 2. Registrar una atención no realizada

![Captura 2](captura_02.png)

En otra solicitud se seleccionó «No se realizó» y se aceptó el aviso. El sistema mostró el mensaje «La atención quedó registrada como no realizada. La persona puede reservar una nueva hora.» y la solicitud volvió al estado «Esperando reserva».

Resultado: Aprobado.

Evidencia 3. Historial de atenciones realizadas

![Captura 3](captura_03.png)

Se ingresó a «Historial de atenciones». El sistema mostró solo las atenciones realizadas, con el número de solicitud, la fecha, la hora, la persona atendida y el tipo de atención, y un filtro por mes. Al final, en «Anuladas o no realizadas», cada atención indica si fue «Anulada» o «No realizada».

Resultado: Aprobado.

Evidencia 4. Edición de una atención realizada

![Captura 4](captura_04.png)

Se seleccionó «Editar» en una atención del historial. El sistema mostró el formulario con la fecha, la hora y el tipo de atención para corregirlos. La persona atendida no se puede cambiar y la fecha debe ser anterior a hoy, porque la atención ya se realizó.

Resultado: Aprobado.

Evidencia 5. Agendar una atención cuando la persona no puede reservar

![Captura 5](captura_05.png)

En una solicitud que esperaba reserva se abrió «¿No puede reservar por su cuenta? Agéndala tú». El sistema mostró solo los días y horas libres dentro de los horarios del profesional y el tipo de atención sugerido. Las horas ocupadas y las que están fuera del horario no se ofrecen.

Resultado: Aprobado.
