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

## Actualización de pruebas funcionales – 14/12/2026

### Antecedentes

Durante las pruebas iniciales se verificó la consulta de solicitudes
desde el perfil administrativo. Posteriormente, se realizaron pruebas
complementarias de acceso por área y protección de documentos adjuntos.

### Resultados actualizados

| Criterio de aceptación | Resultado |
|---|---|
| Consulta de solicitudes por el administrador general | Aprobada parcialmente |
| Restricción de solicitudes según el área del coordinador | Aprobada en entorno local |
| Visualización de identificador, fecha, beneficiario y estado | Aprobada |
| Consulta de antecedentes de la solicitud | Aprobada |
| Acceso protegido a documentos adjuntos | Aprobada en entorno local |
| Consulta sin modificación automática del estado | Pendiente de verificar |

### Evidencias complementarias

#### Evidencia 3. Descarga autorizada de documentos

Se comprobó que un usuario con los permisos correspondientes
puede descargar documentos asociados a una solicitud.

![Descarga autorizada](../../19_descarga_documento_autorizado.png)

Resultado: Aprobado.

#### Evidencia 4. Apertura del documento

Se documentó la apertura del archivo descargado.

![Documento abierto](../../20_documento_abierto.png)

#### Evidencia 5. Restricción de descarga no autorizada

Se comprobó que el sistema bloquea la descarga de documentos
cuando el usuario no posee los permisos correspondientes.

![Descarga no autorizada](../../21_descarga_no_autorizada.png)

Resultado: Aprobado.

#### Evidencia 6. Restricción de solicitudes por área

Se verificó la aplicación de restricciones de acceso a solicitudes
según el área correspondiente al coordinador.

![Restricción por área](../../22_restriccion_por_area.png)

Resultado: Aprobado.

#### Evidencia 7. Bloqueo de acceso a otra área

Se verificó que el sistema impide el acceso directo a solicitudes
pertenecientes a un área no autorizada.

![Acceso bloqueado](../../23_acceso_otra_area_bloqueado.png)

Resultado: Aprobado.

### Consideraciones técnicas

Durante las pruebas iniciales se asignaron temporalmente permisos
al coordinador en la base de datos.

Posteriormente, tras la integración de los cambios del PR #112,
se comprobó mediante pruebas automatizadas la asignación de
permisos según el rol y el área correspondiente, sin intervención
manual.

### Actualización de validaciones – 14/12/2026

#### Evidencia 8. Permisos automáticos del coordinador

Se ejecutaron 21 pruebas automatizadas relacionadas con la gestión
de usuarios, permisos y visualización de solicitudes y citas.

Se verificó que el coordinador recibe los permisos correspondientes
a su rol y que se restringe el acceso a solicitudes de otras áreas.

Resultado: 21 de 21 pruebas aprobadas.

![Permisos automáticos](../../65_validacion_permisos_automaticos_coordinador.png)

#### Evidencia 9. Consulta de solicitudes por el administrador general

Se inició sesión con una cuenta de administrador general y se
accedió al listado de solicitudes de atención.

El sistema permitió visualizar las siete solicitudes registradas
en el entorno local, correspondientes a distintas áreas y estados.

Se seleccionó la solicitud N.º 7, correspondiente al área de
Psicología, cuyo estado inicial era Recibida.

Resultado: Aprobado.

![Listado inicial](../../66_administrador_listado_solicitudes_antes_consulta.png)

#### Evidencia 10. Consulta del detalle de la solicitud

Se accedió al detalle de la solicitud N.º 7 mediante la opción
Revisar, sin registrar una revisión ni modificar los datos.

Se comprobó la visualización de la información del beneficiario,
solicitante, área de atención, fecha, motivo y antecedentes.

Durante la consulta, la solicitud conservó su estado Recibida.

Resultado: Aprobado.

![Consulta del detalle](../../67_administrador_consulta_detalle_sin_modificar_estado.png)

#### Evidencia 11. Conservación del estado después de la consulta

Se regresó al listado de solicitudes y se actualizó la página
para comprobar que la consulta del detalle no ocasionara una
modificación automática del estado.

| Momento de la prueba | Estado |
|---|---|
| Antes de consultar | Recibida |
| Durante la consulta | Recibida |
| Después de consultar y actualizar | Recibida |

Resultado: Aprobado.

![Estado conservado](../../68_administrador_estado_conservado_despues_consulta.png)

### Resultados finales de las validaciones

| Criterio de aceptación | Resultado |
|---|---|
| Consulta de solicitudes por el administrador general | Aprobado |
| Restricción de solicitudes según el área del coordinador | Aprobado |
| Visualización del identificador, fecha, beneficiario y estado | Aprobado |
| Consulta de antecedentes de la solicitud | Aprobado |
| Acceso protegido a documentos adjuntos | Aprobado |
| Consulta sin modificación automática del estado | Aprobado |
| Asignación automática de permisos al coordinador | Aprobado |

### Estado actualizado de la HU04

Validada satisfactoriamente en los escenarios probados en el
entorno local de integración.

Se comprobó el funcionamiento de la consulta de solicitudes,
la visualización de antecedentes, la protección de documentos
adjuntos, las restricciones de acceso por área y la conservación
del estado de la solicitud durante su consulta.

Las pruebas generales de integración finalizaron con 180 de 180
pruebas automatizadas aprobadas.

Se mantienen las evidencias de las pruebas iniciales como
antecedente histórico del proceso de validación.