# HU04 – Consultar y revisar solicitudes recibidas

Requerimientos funcionales asociados: RF06, RF07 y RF08.

Prioridad: Alta.

Objetivo de la prueba: Verificar que el administrador general y el coordinador de área puedan consultar las solicitudes recibidas y revisar sus antecedentes y documentos según los permisos correspondientes.

Resultados de las pruebas funcionales

| Prueba realizada | Resultado |
| --- | --- |
| Consulta de solicitudes por el administrador general | Aprobada parcialmente |
| Restricción de solicitudes según el área del coordinador | Pendiente de verificar |
| Visualización del identificador, fecha, beneficiario y estado | Aprobada |
| Consulta de antecedentes de la solicitud | Aprobada |
| Acceso protegido a documentos adjuntos | No verificable |
| Consulta sin modificación automática del estado | Pendiente de verificar |

Estado de la historia de usuario: Parcialmente validada.

Observaciones: Se comprobó que el administrador puede consultar las solicitudes registradas y visualizar sus antecedentes. Sin embargo, queda pendiente verificar las restricciones de acceso según el área del coordinador y la consulta protegida de documentos adjuntos.

Evidencias de las pruebas funcionales:

Evidencia 1. Consulta de solicitudes recibidas

Se accedió al panel de solicitudes de atención mediante la cuenta del administrador general. El sistema mostró la solicitud de prueba registrada, permitiendo visualizar su identificador, fecha de recepción, beneficiario y estado.

Resultado: Aprobado para la solicitud de prueba.

![Captura 1](captura_01.png)

Evidencia 2. Consulta del detalle de una solicitud

Se accedió al detalle de la solicitud de atención mediante la cuenta del administrador general. El sistema permitió visualizar la información del beneficiario, el área de atención, el motivo de consulta y los antecedentes registrados.

Resultado: Aprobado.

Observación: No fue posible comprobar el acceso protegido a los documentos adjuntos, debido a que la solicitud de prueba no contenía archivos asociados.

![Captura 2](captura_02.png)
