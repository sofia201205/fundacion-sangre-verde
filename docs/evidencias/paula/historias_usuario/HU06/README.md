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

## Actualización de pruebas funcionales – 14/12/2026

### Antecedentes

Durante las pruebas iniciales se comprobó que el administrador
general podía asignar solicitudes aprobadas a profesionales
del área correspondiente. Sin embargo, no fue posible visualizar
la solicitud desde el perfil profesional.

Posteriormente, tras la integración de los cambios del PR #120,
se repitieron las validaciones sobre la versión integrada del
sistema, comprobando el funcionamiento del flujo de asignación
y visualización de solicitudes.

### Evidencia 5. Restricción de asignación de solicitudes no aprobadas

Se accedió mediante una cuenta de administrador general al
detalle de la solicitud N.º 7, correspondiente al área de
Psicología y cuyo estado era Recibida.

Se comprobó que la interfaz no presenta la opción de asignar
un profesional y muestra el siguiente mensaje:

«La solicitud debe estar aprobada para asignar un profesional».

Resultado: Aprobado en la interfaz de usuario.

![Restricción de asignación](../../69_restriccion_asignacion_solicitud_no_aprobada.png)

### Evidencia 6. Verificación de la asignación registrada

Se consultó el detalle de la solicitud N.º 4, correspondiente
a una solicitud de atención psicológica para un familiar.

Se comprobó que la asignación realizada anteriormente permanecía
registrada después de la integración del sistema.

| Campo | Resultado |
|---|---|
| Solicitud | N.º 4 |
| Estado | Aprobada |
| Profesional asignado | Profesional Prueba |
| Área de atención | Psicología |
| Última actualización | 13/12/2026 16:34 |

Resultado: Aprobado.

![Asignación registrada](../../70_asignacion_profesional_solicitud_aprobada.png)

### Evidencia 7. Visualización desde el perfil profesional

Se inició sesión con la cuenta del profesional asignado y se
accedió al módulo Solicitudes asignadas.

Al desplegar la sección Esperando reserva, se visualizó la
solicitud correspondiente a Camila Prueba Familiar, vinculada
al área de Psicología.

Se comprobó que las solicitudes pendientes de reserva se
presentan separadas de las atenciones agendadas.

Resultado: Aprobado.

![Solicitud asignada](../../71_profesional_visualiza_solicitud_asignada.png)

### Evidencia 8. Consulta del detalle desde el perfil profesional

Se seleccionó la opción Ver detalle de la solicitud asignada.

El sistema permitió consultar los siguientes antecedentes:

- Nombre del beneficiario.
- Tipo de beneficiario y vínculo familiar.
- Área de atención.
- Fecha y hora de recepción.
- Motivo de la consulta.
- Antecedentes registrados.
- Estado de la reserva.
- Datos de contacto del solicitante.

Se verificó la correspondencia de los antecedentes con la
solicitud registrada y aprobada desde el perfil administrativo.

Resultado: Aprobado.

![Detalle profesional](../../72_profesional_detalle_solicitud_asignada.png)

### Evidencia 9. Verificación de la vinculación entre solicitudes

Durante la validación se identificó una diferencia entre el
número de solicitud mostrado al administrador y el presentado
al profesional.

Se revisaron los modelos de Django y se realizó una consulta
de lectura en la base de datos local para comprobar la relación
entre ambos registros.

| Modelo | Identificador |
|---|---|
| Solicitud | 4 |
| SolicitudAtencion | 2 |
| solicitud_origen_id | 4 |

Se confirmó que el registro N.º 2 del modelo SolicitudAtencion
se encuentra vinculado a la solicitud original N.º 4 mediante
el campo solicitud_origen, definido como una relación OneToOneField.

La diferencia de numeración corresponde a identificadores
independientes de ambos modelos.

Resultado: Vinculación comprobada correctamente.

![Verificación de vinculación](../../73_verificacion_vinculo_solicitud_atencion.png)

### Observación de usabilidad

Se recomienda unificar el identificador de solicitud presentado
en las interfaces del administrador, solicitante y profesional,
conservando los identificadores internos de los modelos.

Esta mejora permitiría facilitar la trazabilidad de las
solicitudes y evitar confusiones entre los usuarios del sistema.

### Resultados finales de las validaciones

| Criterio de aceptación | Resultado |
|---|---|
| Asignación de una solicitud previamente aprobada | Aprobado |
| Restricción de asignación de solicitudes no aprobadas desde la interfaz | Aprobado |
| Selección de un profesional del área correspondiente | Aprobado |
| Validación cuando no existen profesionales disponibles | Aprobado |
| Registro de la asignación | Aprobado |
| Visualización desde el perfil profesional | Aprobado |
| Consulta del detalle de la solicitud asignada | Aprobado |
| Correspondencia entre los registros de solicitud | Aprobado |

### Estado actualizado de la HU06

Validada satisfactoriamente en los escenarios funcionales
comprobados en el entorno local.

Se verificó que el administrador general puede gestionar
la asignación de solicitudes aprobadas y que el profesional
asignado puede visualizar y consultar sus antecedentes.

La incidencia de visualización registrada durante las pruebas
iniciales no se reprodujo en la versión integrada.

Se conserva la evidencia de la prueba inicial como antecedente
histórico y se registra la diferencia de numeración como
una oportunidad de mejora de usabilidad.