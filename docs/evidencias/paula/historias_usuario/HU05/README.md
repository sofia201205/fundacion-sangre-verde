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

## Actualización de pruebas funcionales – 14/12/2026

### Objetivo

Verificar que el coordinador de área pueda aprobar y rechazar
solicitudes de atención, actualizar sus estados y comunicar
los resultados mediante las notificaciones internas del sistema.

### Evidencia 4. Aprobación desde el coordinador

Se inició sesión con una cuenta activa de coordinador del
área de Psicología.

Se seleccionó la solicitud N.º 7, cuyo estado inicial era
Recibida, y se registró su aprobación.

El sistema permitió guardar la revisión y actualizar
el estado de la solicitud.

Resultado: Aprobado.

![Aprobación](../../86_coordinador_solicitud_aprobada.png)

### Evidencia 5. Rechazo desde el coordinador

Se seleccionó la solicitud N.º 5, correspondiente al área
de Psicología y cuyo estado inicial era Recibida.

Se registró su rechazo y se comprobó la actualización
del estado correspondiente.

Resultado: Aprobado.

![Rechazo](../../87_coordinador_solicitud_rechazada.png)

### Evidencia 6. Actualización de estados

Se consultó nuevamente el listado de solicitudes desde
el perfil del coordinador.

| Solicitud | Estado inicial | Estado final |
|---|---|---|
| N.º 7 | Recibida | Aprobada |
| N.º 5 | Recibida | Rechazada |

Resultado: Aprobado.

![Estados actualizados](../../88_coordinador_estados_actualizados.png)

### Evidencia 7. Recepción de notificaciones internas

Se inició sesión con la cuenta del solicitante y se accedió
a la sección Mis notificaciones.

Se comprobó la recepción de las notificaciones correspondientes
a la aprobación y al rechazo de las solicitudes evaluadas.

Resultado: Aprobado.

![Notificaciones internas](../../89_solicitante_notificaciones_aprobacion_rechazo.png)

### Evidencia 8. Consulta de estados desde el solicitante

Se accedió al módulo Mis solicitudes y se verificó que los
estados registrados por el coordinador se reflejaran
en la cuenta del solicitante.

Resultado: Aprobado.

![Estados del solicitante](../../90_solicitante_estados_actualizados.png)

### Resultados actualizados

| Validación | Resultado |
|---|---|
| Aprobación desde el administrador general | Aprobada |
| Aprobación desde el coordinador | Aprobada |
| Rechazo desde el coordinador | Aprobada |
| Actualización de estados en los casos probados | Aprobada |
| Almacenamiento de modificaciones | Aprobada |
| Edición de observaciones | Aprobada |
| Recepción de notificaciones internas | Aprobada |
| Visualización de estados desde el solicitante | Aprobada |
| Envío de notificaciones por correo electrónico | Pendiente de verificar |

### Estado actualizado de la HU05

Parcialmente validada.

Se comprobó satisfactoriamente el funcionamiento del flujo
de aprobación y rechazo de solicitudes desde el coordinador,
la actualización de estados y la comunicación de resultados
mediante notificaciones internas.

Queda pendiente confirmar la implementación y validar el
envío de notificaciones mediante correo electrónico.

Se conservan las evidencias anteriores como antecedente
del proceso de validación.