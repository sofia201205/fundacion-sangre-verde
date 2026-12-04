# HU14 – Registrar y revisar solicitudes de permuta

RF relacionados: RF28 y RF29.

Prioridad: Media.

Objetivo: Verificar que el sistema permita registrar solicitudes de permuta institucional y que el administrador pueda revisarlas, aprobarlas o rechazarlas.

Resultados de las pruebas funcionales

| Funcionalidad evaluada | Resultado |
| --- | --- |
| Disponibilidad del formulario de permutas | Aprobada |
| Solicitud de ciudad actual, destino, grado y credencial TICAR | Aprobada |
| Validación de formulario vacío | Aprobada |
| Registro de solicitud con documento adjunto | Aprobada |
| Estado inicial pendiente de revisión | Aprobada |
| Almacenamiento de la solicitud | Aprobada |
| Aprobación desde el panel administrativo | Aprobada |
| Publicación de solicitudes aprobadas | Aprobada |
| Rechazo y almacenamiento del motivo | Aprobada |
| Retiro de solicitudes rechazadas del banco de permutas | Aprobada |
| Envío de notificaciones por correo electrónico | Pendiente de verificar |
| Presentación de una nueva solicitud después del rechazo | Pendiente de verificar |
| Permisos específicos del funcionario | Pendiente de verificar |
| Consulta del documento adjunto por el administrador | Pendiente de verificar |

Estado de la historia de usuario: Parcialmente validada.

Observaciones: El sistema permite registrar solicitudes de permuta, validar campos obligatorios en el formulario y gestionar su aprobación o rechazo mediante el panel administrativo de Django. Se comprobó que las solicitudes aprobadas aparecen en el banco de permutas y que las rechazadas dejan de visualizarse. Sin embargo, queda pendiente verificar las notificaciones por correo electrónico, la presentación de una nueva solicitud después del rechazo, la consulta del documento adjunto y los permisos específicos del funcionario, debido a que las pruebas se realizaron utilizando una cuenta de administrador.

Evidencias de las pruebas funcionales

Evidencia 1. Disponibilidad del Banco de Permutas Institucionales

Se accedió al módulo de permutas institucionales y se verificó la disponibilidad del listado de solicitudes y del botón para registrar nuevas solicitudes de permuta.

Resultado: Aprobado.

![Captura 1](captura_01.png)

Evidencia 2. Formulario de registro de permuta

Se verificó que el formulario solicita la ciudad de trabajo actual, la ciudad de destino deseada, el grado institucional y la credencial institucional TICAR, de acuerdo con los campos establecidos en la historia de usuario.

Resultado: Aprobado.

![Captura 2](captura_02.png)

Evidencia 3. Validación de campos obligatorios

Se intentó enviar el formulario de solicitud de permuta sin completar los campos requeridos. El navegador mostró un mensaje de advertencia e impidió continuar con el registro de la solicitud vacía.

Resultado: Aprobado.

![Captura 3](captura_03.png)

Evidencia 4. Registro exitoso de solicitud de permuta

Se completó y envió el formulario utilizando datos ficticios y un documento de prueba. El sistema confirmó el registro de la solicitud en estado «Pendiente de revisión», sin publicarla inmediatamente en el banco de permutas.

Resultado: Aprobado.

![Captura 4](captura_04.png)

Evidencia 5. Almacenamiento de la solicitud de permuta

Se accedió al panel administrativo de Django y se comprobó que la solicitud de permuta desde Coquimbo hacia Santiago quedó registrada correctamente en el sistema.

Resultado: Aprobado.

![Captura 5](captura_05.png)

Evidencia 6. Verificación del estado inicial de la solicitud

Se revisó el detalle de la solicitud desde el panel administrativo de Django y se comprobó que los datos ingresados quedaron almacenados correctamente, junto con el estado inicial «Pendiente de revisión».

Resultado: Aprobado.

![Captura 6](captura_06.png)

Evidencia 7. Estados disponibles de la solicitud

Se verificó que el administrador puede seleccionar entre los estados «Pendiente de revisión», «Aprobada» y «Rechazada», permitiendo gestionar el proceso de revisión de las solicitudes de permuta.

Resultado: Aprobado.

![Captura 7](captura_07.png)

Evidencia 8. Aprobación de la solicitud de permuta

Se modificó el estado de la solicitud de permuta a «Aprobada» desde el panel administrativo de Django. El sistema mostró un mensaje de confirmación, indicando que la modificación se guardó correctamente.

Resultado: Aprobado.

![Captura 8](captura_08.png)

Evidencia 9. Publicación de la solicitud aprobada

Se ingresó nuevamente al Banco de Permutas Institucionales y se comprobó que la solicitud de Coquimbo hacia Santiago apareció publicada después de su aprobación por el administrador.

Resultado: Aprobado.

![Captura 9](captura_09.png)

Evidencia 10. Rechazo de la solicitud de permuta

Se modificó el estado de la solicitud a «Rechazada» y se ingresó el motivo correspondiente desde el panel administrativo de Django. El sistema confirmó que la modificación se guardó correctamente.

Resultado: Aprobado.

![Captura 10](captura_10.png)

Evidencia 11. Retiro de la solicitud rechazada

Se ingresó nuevamente al Banco de Permutas Institucionales y se comprobó que la solicitud de Coquimbo hacia Santiago dejó de aparecer en el listado después de ser rechazada por el administrador.

Resultado: Aprobado.

![Captura 11](captura_11.png)

Evidencia 12. Almacenamiento del motivo de rechazo

Se revisó nuevamente el detalle de la solicitud desde el panel administrativo de Django y se comprobó que el estado «Rechazada» y el motivo del rechazo quedaron almacenados correctamente en el sistema.

Resultado: Aprobado.

![Captura 12](captura_12.png)
