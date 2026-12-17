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

## Implementación de notificaciones por correo electrónico – 14/12/2026

### Requerimiento funcional RF14

Se implementó el envío automático de notificaciones por correo
electrónico al solicitante cuando cambia el estado de su solicitud,
conforme a los criterios de aceptación de la HU05 y la tarea
PAU05, correspondiente a la Issue #48.

### Implementación técnica

Se incorporó el archivo notificaciones.py en el módulo de
solicitudes y se integró la función enviar_correo_cambio_estado
en las vistas de registro de revisión y actualización de estado.

La implementación contempla los siguientes aspectos:

- Envío automático ante cambios efectivos de estado.
- Conservación de las notificaciones internas.
- Prevención de correos duplicados cuando el estado no cambia.
- Utilización de la configuración general de correo de Django.
- Envío posterior a la confirmación de la transacción.
- Protección de la información confidencial del beneficiario.
- Conservación de la revisión ante fallos del servicio de correo.

No se incorporaron credenciales ni se modificó la configuración
SMTP general del proyecto.

### Evidencia 9. Pruebas automatizadas de correo electrónico

Se incorporaron nueve pruebas automatizadas para comprobar
el funcionamiento de la generación de correos electrónicos.

| Validación | Resultado |
|---|---|
| Correo de solicitud aprobada | Aprobada |
| Correo de solicitud rechazada | Aprobada |
| Correo de solicitud recibida | Aprobada |
| Correo de solicitud revisada | Aprobada |
| Destinatario correcto | Aprobada |
| Envío posterior a la confirmación de la transacción | Aprobada |
| Prevención de envío sin correo registrado | Aprobada |
| Identificación del número de solicitud | Aprobada |
| Protección de información confidencial | Aprobada |

Resultado: 9 de 9 pruebas aprobadas.

![Pruebas de correo](../../91_pruebas_automatizadas_correo_hu05.png)

### Evidencia 10. Pruebas de integración

Se incorporaron cinco pruebas adicionales para comprobar
la integración del envío de correos con las acciones
realizadas por el coordinador de área.

| Validación | Resultado |
|---|---|
| Envío al aprobar una solicitud | Aprobada |
| Envío al rechazar una solicitud | Aprobada |
| Envío al actualizar el estado | Aprobada |
| Prevención de correos duplicados | Aprobada |
| Conservación de notificaciones internas | Aprobada |

Resultado acumulado: 14 de 14 pruebas aprobadas.

![Integración de notificaciones](../../92_integracion_notificaciones_correo_hu05.png)

### Evidencia 11. Manejo de fallos del servicio de correo

Se simuló un fallo de conexión del servicio de correo electrónico.

Se comprobó que el sistema conserva el estado actualizado
de la solicitud y su notificación interna, incluso cuando
no es posible completar el envío del correo.

Resultado acumulado: 15 de 15 pruebas aprobadas.

![Pruebas de notificaciones](../../93_pruebas_notificaciones_hu05_15_aprobadas.png)

### Evidencia 12. Pruebas generales posteriores a la implementación

Se ejecutó la suite completa de pruebas automatizadas
del proyecto en el entorno local mediante Docker.

| Resultado | Cantidad |
|---|---|
| Pruebas anteriores | 180 |
| Nuevas pruebas de notificaciones | 15 |
| Total de pruebas ejecutadas | 195 |
| Pruebas aprobadas | 195 |
| Fallos | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 128,067 segundos |

![Pruebas generales](../../94_pruebas_generales_195_aprobadas.png)

### Alcance de las pruebas

Las pruebas automatizadas utilizaron el sistema de correo
en memoria de Django, permitiendo verificar la generación,
contenido, destinatario y comportamiento de los mensajes
sin realizar envíos externos.

Queda pendiente verificar la recepción efectiva de correos
en una bandeja real mediante la configuración SMTP general
del proyecto.

### Estado actualizado de la HU05

Funcionalidad implementada y validada mediante pruebas
funcionales y automatizadas en el entorno local.

Se comprobó el registro de aprobaciones y rechazos,
la actualización de estados, la conservación de las
notificaciones internas y la generación automática de
correos electrónicos ante cambios de estado.

Las 195 pruebas generales finalizaron satisfactoriamente.

Pendiente de validación final de entrega mediante SMTP.