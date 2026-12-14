# HU13 – Gestionar recordatorios de aportes mensuales

Requerimientos funcionales asociados: RF25, RF26 y RF27.

Prioridad: Media.

Objetivo de la prueba: Verificar el funcionamiento del registro de aportantes mensuales, la validación de datos y la gestión de recordatorios de aportes a la Fundación Sangre Verde.

Resultados de las pruebas funcionales

| Prueba realizada | Resultado |
| --- | --- |
| Disponibilidad del formulario de suscripción | Aprobada |
| Registro de aportante mensual | Aprobada |
| Validación del formato del correo electrónico | Aprobada |
| Bloqueo de registros duplicados | Aprobada |
| Almacenamiento de los datos del aportante | Aprobada |
| Envío de recordatorios mensuales con datos bancarios | Pendiente de verificar |
| Disponibilidad del enlace de cancelación | Pendiente de verificar |
| Confirmación de cancelación y detención de envíos | Pendiente de verificar |

Estado de la historia de usuario: Parcialmente validada.

Observaciones: El sistema permite registrar aportantes mensuales, solicitar el consentimiento para el tratamiento de datos y validar el correo electrónico, evitando registros duplicados. Se comprobó el almacenamiento de los datos mediante el panel administrativo de Django. Sin embargo, no se encontraron recordatorios registrados durante las pruebas, por lo que queda pendiente verificar el envío de correos mensuales y el funcionamiento del mecanismo de cancelación de la suscripción.

Evidencias de las pruebas funcionales:

Evidencia 1. Formulario de suscripción mensual

Se verificó que la plataforma dispone de un formulario de registro de aportantes mensuales, el cual solicita nombres, apellidos, correo electrónico y consentimiento para el tratamiento de datos personales y la recepción de recordatorios mensuales.

Resultado: Aprobado.

![Captura 1](captura_01.png)

Evidencia 2. Formulario de suscripción completado

Se completó el formulario de suscripción mensual utilizando datos ficticios y se seleccionó la casilla de consentimiento para el tratamiento de datos personales y la recepción de recordatorios mensuales.

Resultado: Aprobado.

![Captura 2](captura_02.png)

Evidencia 3. Registro exitoso del aportante mensual

Se envió el formulario de suscripción mensual con los datos solicitados y el consentimiento correspondiente. El sistema mostró un mensaje de confirmación, indicando que la suscripción fue realizada correctamente.

Resultado: Aprobado.

![Captura 3](captura_03.png)

Evidencia 4. Bloqueo de registros duplicados

Se intentó registrar nuevamente al aportante mensual utilizando el mismo correo electrónico. El sistema detectó que el correo ya se encontraba registrado e impidió generar una suscripción duplicada.

Resultado: Aprobado.

![Captura 4](captura_04.png)

Evidencia 5. Validación del correo electrónico

Se intentó registrar un aportante mensual utilizando un correo electrónico con formato incorrecto. El formulario mostró un mensaje de validación e impidió continuar con el registro.

Resultado: Aprobado.

![Captura 5](captura_05.png)

Evidencia 6. Almacenamiento del aportante mensual

Se accedió al panel administrativo de Django y se comprobó que María Prueba Aportante quedó registrada correctamente. Además, se verificó que no se generaron registros duplicados asociados al mismo correo electrónico.

Resultado: Aprobado.

![Captura 6](captura_06.png)

Evidencia 7. Verificación de recordatorios mensuales

Se revisó el apartado de recordatorios de aportes en el panel administrativo de Django. Durante la prueba no se encontraron recordatorios registrados, por lo que no fue posible comprobar el envío de correos mensuales ni el mecanismo de cancelación de la suscripción.

Resultado: Pendiente de verificar.

![Captura 7](captura_07.png)
