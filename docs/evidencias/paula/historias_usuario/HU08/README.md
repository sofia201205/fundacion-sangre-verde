# HU08 – Registrar y consultar atenciones realizadas

Requerimientos funcionales asociados: RF15 y RF16.
 Prioridad: Media.
 Objetivo de la prueba: Verificar que el profesional pueda registrar atenciones vinculadas a sus solicitudes y consultar su historial.

Estado de la historia de usuario: Implementada.
Observaciones: Las pruebas fueron satisfactorias. Los mensajes de validación de los campos obligatorios igual que lo observado en HU01.

Evidencias de las pruebas funcionales:

Evidencia 1. Formulario de registro de atención

Desde una solicitud asignada se seleccionó "Registrar atención". El sistema mostró el formulario con los campos fecha, hora, persona atendida y tipo de atención.

![Captura 1](captura_01.png)

Evidencia 2. Validación de campos obligatorios

![Captura 2](captura_02.png)

Se intentó guardar la atención con los campos vacíos. El sistema impidió el registro y mostró un mensaje en cada campo obligatorio.

Evidencia 3. Registro de una atención

![Captura 3](captura_03.png)

Se completaron los datos y se guardó la atención. El sistema volvió al listado de solicitudes asignadas, donde la solicitud ahora muestra la opción "Editar atención".

Evidencia 4. Historial de atenciones realizadas

![Captura 4](captura_04.png)

Se ingresó a "Atenciones realizadas". La atención registrada aparece en el historial con su fecha, hora, persona atendida, tipo de atención y estado "Activa".

Evidencia 5. Edición y anulación de una atención

![Captura 5](captura_05.png)

Se seleccionó la opción "Editar" en una atención activa. El sistema mostró el formulario con los datos registrados para modificarlos y una sección separada para anular la atención. Luego se seleccionó "Anular atención" y se confirmó la acción. La atención quedó registrada en el historial con estado "Anulada" y en modo solo lectura.
