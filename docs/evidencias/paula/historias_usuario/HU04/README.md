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

Durante las pruebas locales se asignaron temporalmente permisos
al coordinador en la base de datos. Se encuentra pendiente verificar
la asignación automática de permisos después de incorporar los
cambios del PR #112.

### Aspectos pendientes

- Verificar que la consulta de una solicitud no modifique
  automáticamente su estado.
- Completar la validación del acceso del administrador general.
- Comprobar los permisos automáticos del coordinador.
- Repetir las pruebas sobre la versión integrada.

### Estado actualizado de la HU04

Parcialmente validada.

Se verificaron satisfactoriamente las restricciones de acceso
por área y la protección de documentos adjuntos en el entorno
local de pruebas.
