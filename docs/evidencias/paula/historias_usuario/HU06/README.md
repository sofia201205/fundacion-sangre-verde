# HU06 – Asignar solicitudes a profesionales

Requerimiento funcional asociado: RF10.

Prioridad: Alta.

Objetivo de la prueba: Verificar que las solicitudes validadas puedan asignarse a profesionales del área correspondiente y que estos puedan visualizar las solicitudes asignadas.

Resultados de las pruebas funcionales

| Prueba realizada | Resultado |
| --- | --- |
| Asignación de una solicitud previamente aprobada | Aprobada |
| Restricción de asignación de solicitudes no validadas | Pendiente de verificar |
| Selección de un profesional del área correspondiente | Aprobada |
| Validación cuando no existen profesionales disponibles | Aprobada |
| Registro de la asignación | Aprobada |
| Visualización de la solicitud desde el perfil profesional | No aprobada en esta prueba |

Estado de la historia de usuario: Parcialmente implementada según las pruebas realizadas.

Observaciones: Se comprobó que el administrador puede seleccionar un profesional del área correspondiente y registrar correctamente la asignación. Para realizar la prueba fue necesario vincular al profesional con el área de Psicología mediante el panel de administración de Django.

Sin embargo, al iniciar sesión con la cuenta del profesional asignado, la solicitud no apareció en su panel, incluso después de actualizar la página. Queda pendiente verificar la causa de este comportamiento en el entorno de pruebas utilizado.

Evidencias de las pruebas funcionales:

Evidencia 1. Validación de profesionales disponibles

Se intentó asignar una solicitud de atención psicológica cuando no existían profesionales activos vinculados al área correspondiente. El sistema mostró un mensaje informativo indicando que no había profesionales disponibles e impidió continuar con la asignación.

Resultado: Aprobado.

![Captura 1](captura_01.png)

Evidencia 2. Selección del profesional

Se accedió al formulario de asignación de profesionales y se seleccionó al usuario «Profesional Prueba», previamente vinculado al área de Psicología. El sistema permitió seleccionar al profesional disponible para realizar la asignación de la solicitud de atención.

Resultado: Aprobado.

![Captura 2](captura_02.png)

Evidencia 3. Registro de la asignación

Se guardó la asignación de la solicitud de atención al profesional seleccionado. El sistema registró correctamente el nombre del profesional, el área de atención, el usuario responsable de la asignación y la fecha de actualización.

Resultado: Aprobado.

Evidencia 4. Visualización de solicitudes asignadas

![Captura 3](captura_03.png)

Se inició sesión con la cuenta del profesional al que se había asignado la solicitud de atención psicológica. El sistema permitió acceder al panel de solicitudes asignadas, pero no mostró la solicitud previamente registrada, incluso después de actualizar la página.

Resultado: No aprobado en esta prueba.

Observación: Queda pendiente verificar la causa por la cual la solicitud asignada no aparece en el panel del profesional en el entorno de pruebas utilizado.

![Captura 4](captura_04.png)
