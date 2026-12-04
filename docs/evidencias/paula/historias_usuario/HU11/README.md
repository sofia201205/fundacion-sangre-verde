# HU11 – Revisar y evaluar postulaciones de voluntariado

Requerimientos funcionales asociados: RF22 y RF23.

Prioridad: Alta.

Objetivo de la prueba: Verificar que los usuarios autorizados puedan consultar las postulaciones de voluntariado, revisar sus antecedentes y registrar los resultados de evaluación.

Resultados de las pruebas funcionales

| Prueba realizada | Resultado |
| --- | --- |
| Consulta de postulaciones desde el panel administrativo | Aprobada |
| Consulta de datos personales | Aprobada |
| Consulta del registro de documentos adjuntos | Aprobada |
| Registro de evaluación aprobada | Aprobada |
| Registro de evaluación rechazada | Aprobada |
| Almacenamiento del resultado de evaluación | Aprobada |
| Actualización automática del estado desde Django | No aprobada |
| Apertura de documentos adjuntos | Pendiente de verificar |
| Evaluación desde el perfil del coordinador | Pendiente de verificar |

Estado de la historia de usuario: Parcialmente validada.

Observaciones: El sistema permite consultar las postulaciones y registrar los resultados de evaluación mediante el panel administrativo de Django. Sin embargo, al registrar una evaluación rechazada, la postulación mantiene su estado Pendiente. Queda pendiente verificar el funcionamiento completo desde la interfaz principal y los permisos del coordinador.

Evidencias de las pruebas funcionales:

Evidencia 1. Consulta de postulaciones de voluntariado

Se accedió al listado de postulaciones mediante el panel administrativo de Django. Se verificó que el sistema permite consultar los postulantes registrados, sus datos personales, el área de interés, el estado y la fecha de postulación.

Resultado: Aprobado.

![Captura 1](captura_01.png)

Evidencia 2. Consulta de datos personales y documentos

Se consultaron los antecedentes personales de la postulante Camila Prueba Voluntariado mediante el panel administrativo de Django. Se verificó la disponibilidad de los datos registrados y la existencia de los tres documentos asociados a su postulación, sin comprobar la apertura individual de los archivos.

Resultado: Aprobado parcialmente.

![Captura 2](captura_02.png)

![Captura 3](captura_03.png)

Evidencia 3. Registro de evaluación de una postulación

Se completó el formulario de evaluación mediante el panel administrativo de Django, seleccionando la postulación de Camila Prueba Voluntariado, el usuario evaluador, el resultado Rechazada y las observaciones correspondientes.

Resultado: Aprobado.

![Captura 4](captura_04.png)

Evidencia 4. Almacenamiento de los resultados de evaluación

Se verificó que el sistema almacena los resultados de las evaluaciones de voluntariado. En el listado del panel administrativo aparecen dos evaluaciones registradas, una aprobada y otra rechazada, junto con el evaluador y la fecha correspondiente.

Resultado: Aprobado.

![Captura 5](captura_05.png)

Evidencia 5. Inconsistencia en el estado de la postulación

Después de registrar la evaluación de Camila Prueba Voluntariado como Rechazada mediante el panel administrativo de Django, se consultó nuevamente el listado de postulaciones. Se observó que la postulación mantenía su estado Pendiente, pese a contar con una evaluación registrada.

Resultado: No aprobado.

Observación: Queda pendiente verificar la actualización automática del estado mediante el flujo de evaluación de la interfaz principal.

![Captura 6](captura_06.png)
