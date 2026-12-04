# HU05 – Evaluar solicitudes y comunicar su estado

Requerimientos funcionales asociados: RF09, RF13 y RF14.

Prioridad: Alta.

Objetivo de la prueba: Verificar que el sistema permita registrar el resultado de la revisión, actualizar el estado de las solicitudes y notificar al solicitante sobre los cambios realizados.

Resultados de las pruebas funcionales

| Prueba realizada | Resultado |
| --- | --- |
| Registro de aprobación de una solicitud desde el perfil administrativo | Aprobada |
| Aprobación y rechazo desde el perfil del coordinador | Pendiente de verificar |
| Actualización del estado de la solicitud | Aprobada parcialmente |
| Almacenamiento del estado actualizado | Aprobada |
| Edición de las observaciones de revisión | Aprobada |
| Envío de notificaciones por correo electrónico | Pendiente de verificar |

Estado de la historia de usuario: Parcialmente validada.

Observaciones: Se comprobó que el sistema permite registrar la aprobación de una solicitud, editar las observaciones de revisión y actualizar su estado, almacenando correctamente los cambios realizados. Sin embargo, queda pendiente completar las pruebas desde el perfil del coordinador de área y verificar el envío de notificaciones por correo electrónico al solicitante.

Evidencias de las pruebas funcionales:

Evidencia 1. Registro de aprobación de una solicitud

Se accedió al detalle de una solicitud de atención psicológica mediante la cuenta del administrador general. Se registró el resultado de la revisión como «Aprobada» y se ingresaron las observaciones correspondientes. El sistema guardó correctamente la revisión y mostró el estado actualizado de la solicitud.

Resultado: Aprobado desde el perfil administrativo.

![Captura 1](captura_01.png)

Evidencia 2. Edición de las observaciones de revisión

Se accedió a una revisión previamente registrada y se modificaron las observaciones correspondientes a la aprobación de la solicitud de atención psicológica. El sistema guardó correctamente los cambios y mostró la información actualizada en el detalle de la solicitud.

Resultado: Aprobado.

![Captura 2](captura_02.png)

Evidencia 3. Actualización del estado de la solicitud

Se accedió a la opción de actualización del estado de una solicitud previamente aprobada. Se modificó su estado de «Aprobada» a «Revisada». El sistema guardó correctamente el cambio y mostró el nuevo estado en el detalle de la solicitud.

Resultado: Aprobado para el cambio de estado realizado.

Observación: Queda pendiente verificar el envío de notificaciones por correo electrónico al solicitante.

![Captura 3](captura_03.png)
