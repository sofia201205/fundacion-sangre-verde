# HU03 – Solicitar atención a la Fundación

Requerimientos funcionales asociados: RF03, RF04 y RF05.

Prioridad: Alta.

Objetivo de la prueba: Verificar que el beneficiario pueda registrar y enviar una solicitud de atención para sí mismo o para un familiar.

Resultados de las pruebas funcionales

| Prueba realizada | Resultado |
| --- | --- |
| Selección del destinatario de la atención | No verificable |
| Registro de datos del familiar y funcionario titular | No verificable |
| Selección del área de atención y motivo de consulta | No verificable |
| Validación de campos obligatorios y documentos adjuntos | No verificable |
| Envío de solicitud y generación de comprobante | No verificable |

Estado de la historia de usuario: Validación bloqueada.

Observaciones: Al intentar acceder al módulo de solicitudes desde la página principal, el sistema redirige al formulario de inicio de sesión. Además, se revisaron los paneles administrativos de solicitudes de atención y solicitudes para asignar, sin encontrar una opción para registrar nuevas solicitudes.

Debido a las dificultades de acceso a una cuenta de beneficiario, no fue posible comprobar los criterios de aceptación de esta historia de usuario.

Evidencias de las pruebas funcionales

![Captura 1](captura_01.png)

Evidencia 1. Acceso al módulo de solicitudes

Se intentó acceder al módulo de solicitudes desde la página principal de la Fundación. El sistema redirigió al usuario al formulario de inicio de sesión, impidiendo continuar con el registro de una solicitud sin una cuenta autenticada.

Resultado: Validación bloqueada por falta de acceso a una cuenta de beneficiario.

![Captura 2](captura_02.png)

Evidencia 2. Revisión del panel de solicitudes de atención

Se accedió al panel de solicitudes de atención mediante la cuenta del administrador. El sistema mostró el listado de solicitudes sin registros existentes y no presentó una opción para crear nuevas solicitudes desde esta pantalla.

Resultado: Registro de solicitudes no verificable desde el perfil administrativo.

Evidencia 3. Revisión de solicitudes para asignar

![Captura 3](captura_03.png)

Se accedió a la sección «Solicitudes para asignar» desde el perfil administrativo. El sistema mostró que no existían solicitudes registradas y no presentó una opción para ingresar nuevas solicitudes de atención.

Resultado: Validación bloqueada por falta de acceso al formulario de registro de solicitudes.

## Actualización de pruebas funcionales – 14/12/2026

### Antecedentes

Durante las pruebas iniciales, la validación de esta historia de
usuario quedó bloqueada debido a la falta de acceso a una cuenta
de beneficiario.

Posteriormente, se realizaron nuevas pruebas utilizando una cuenta
con rol de solicitante, permitiendo acceder al formulario y verificar
las funcionalidades incorporadas.

### Resultados actualizados

| Criterio de aceptación | Resultado |
|---|---|
| Selección del destinatario de la atención | Aprobado |
| Registro de datos del familiar y asociación con el titular | Aprobado para los casos probados |
| Selección del área de atención y motivo de consulta | Aprobado |
| Validación de campos obligatorios y documentos adjuntos | Parcialmente validado |
| Envío de solicitud y generación de comprobante | Parcialmente validado |

### Funcionalidades verificadas

- Creación de solicitudes para el titular.
- Creación de solicitudes para familiares.
- Asociación del beneficiario con la solicitud.
- Validación de campos familiares obligatorios.
- Validación del dígito verificador del RUT.
- Normalización del RUT.
- Reutilización de beneficiarios para un mismo titular.
- Visualización dinámica de los campos familiares.
- Conservación de los datos al cambiar de destinatario.

### Evidencias complementarias

![Solicitud titular](../../05_solicitud_titular.png)

Evidencia 4. Registro de solicitud para titular.

![Solicitud familiar](../../06_solicitud_familiar.png)

Evidencia 5. Registro de solicitud para familiar.

![Campos obligatorios](../../07_validacion_campos_obligatorios.png)

Evidencia 6. Validación de campos obligatorios.

![RUT inválido](../../08_validacion_rut_invalido.png)

Evidencia 7. Validación del RUT del familiar.

![Pruebas automatizadas](../../29_pruebas_creacion_y_duplicados_beneficiarios.png)

Evidencia 8. Ejecución satisfactoria de nueve pruebas automatizadas.

![Formulario titular](../../34_formulario_dinamico_titular.png)

Evidencia 9. Visualización del formulario para el titular.

![Formulario familiar](../../35_formulario_dinamico_familiar.png)

Evidencia 10. Visualización de campos familiares.

![Conservación de datos](../../36_conservacion_datos_familiar.png)

Evidencia 11. Conservación de datos al cambiar de destinatario.

### Pruebas automatizadas

Se incorporaron nueve pruebas automatizadas específicas para
solicitudes de titulares y familiares. Todas fueron aprobadas
en la rama de desarrollo antes de la integración.

### Validación con el cliente

El 14/12/2026 se recibió la aclaración del cliente respecto
al registro de beneficiarios familiares. Se confirmó que un hijo
puede estar asociado a ambos padres y que es suficiente que uno
de ellos realice el registro.

### Aspectos pendientes

- Completar la validación de documentos adjuntos.
- Verificar la generación del comprobante de solicitud.
- Validar la asociación de un familiar con distintos titulares
  autorizados.
- Repetir las pruebas sobre la versión integrada.

### Estado actualizado de la HU03

Parcialmente validada.

Se superó el bloqueo inicial de acceso y se comprobó el
funcionamiento de las principales funcionalidades de registro
de solicitudes para titulares y familiares.
