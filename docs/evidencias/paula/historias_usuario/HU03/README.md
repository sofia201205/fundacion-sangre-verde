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

## Actualización de validaciones funcionales – 14/12/2026

### Validación de documentos adjuntos

Se realizaron doce pruebas específicas sobre el campo
de archivos adjuntos del formulario de solicitudes.

| Prueba realizada | Resultado |
|---|---|
| Solicitud sin documentos adjuntos | Aprobada |
| Rechazo de extensión no permitida | Aprobada |
| Rechazo de archivos superiores a 5 MB | Aprobada |
| Rechazo de más de cinco documentos | Aprobada |
| Rechazo de PDF con cabecera incorrecta | Aprobada |
| Rechazo de imagen con contenido incorrecto | Aprobada |
| Aceptación de imagen PNG válida | Aprobada |
| Aceptación de imagen JPG válida | Aprobada |
| Aceptación de imagen JPEG válida | Aprobada |
| Aceptación de documento PDF válido | Aprobada |
| Aceptación de cinco archivos válidos | Aprobada |
| Aceptación de documentos combinados | Aprobada |

Resultado: 12 de 12 pruebas aprobadas.

![Validaciones de documentos](../../37_validaciones_documentos_adjuntos.png)

![Documentos válidos](../../38_documentos_validos_adjuntos.png)

### Implementación del comprobante de solicitud

Se incorporó la generación automática de un comprobante
después del envío exitoso de una solicitud de atención,
de acuerdo con los criterios de aceptación de la HU03.

El comprobante contiene:

- Identificador único de la solicitud.
- Nombre del beneficiario.
- Área de atención.
- Fecha de registro.
- Hora de registro.
- Estado inicial Recibida.
- Opción de impresión y almacenamiento en PDF.

Además, se incorporó la posibilidad de consultar
posteriormente el comprobante desde Mis solicitudes.

### Evidencia 12. Listado de solicitudes con comprobantes

Se verificó la incorporación de una columna que permite
consultar el comprobante asociado a cada solicitud.

Resultado: Aprobado.

![Listado de solicitudes](../../39_listado_solicitudes_comprobante.png)

### Evidencia 13. Visualización del comprobante

Se comprobó que el sistema presenta los datos de recepción
correspondientes a la solicitud seleccionada.

Resultado: Aprobado.

![Comprobante de solicitud](../../40_comprobante_solicitud.png)

### Evidencia 14. Impresión y almacenamiento en PDF

Se comprobó que el documento puede imprimirse y guardarse
como PDF mediante el navegador, conservando la información
del comprobante en una sola página durante la prueba.

Resultado: Aprobado.

![Vista previa PDF](../../41_vista_previa_comprobante_pdf.png)

### Evidencia 15. Generación automática del comprobante

Se registró una nueva solicitud de atención para el titular.
Después del envío exitoso, el sistema redirigió automáticamente
al comprobante correspondiente a la solicitud N.º 7.

Resultado: Aprobado.

![Generación automática](../../42_generacion_automatica_comprobante.png)

### Evidencia 16. Validación del beneficiario titular

Se verificó mediante una consulta a la base de datos local
que el solicitante y el beneficiario correspondían a la
misma persona, con vínculo Titular.

Resultado: Aprobado.

![Validación del titular](../../43_validacion_comprobante_titular.png)

### Evidencia 17. Restricción de acceso sin autenticación

Se intentó consultar un comprobante sin iniciar sesión.
El sistema redirigió al formulario de autenticación sin
exponer la información de la solicitud.

Resultado: Aprobado.

![Acceso sin autenticación](../../44_comprobante_acceso_sin_autenticacion.png)

### Evidencia 18. Privacidad del listado entre titulares

Se inició sesión con una segunda cuenta de solicitante.
Se comprobó que el listado no mostraba las solicitudes
registradas por el primer titular.

Resultado: Aprobado.

![Privacidad del listado](../../54_privacidad_listado_solicitudes.png)

### Evidencia 19. Restricción de acceso a comprobantes ajenos

Se comprobó que una segunda cuenta de solicitante no
podía visualizar el comprobante de la solicitud N.º 7,
perteneciente a otro titular.

El sistema respondió con un mensaje de recurso no
encontrado, protegiendo los datos del beneficiario.

Resultado: Aprobado.

![Acceso restringido](../../55_bloqueo_comprobante_otro_titular.png)

### Integración de funcionalidades

Se integraron los cambios incorporados en la rama main
después de la aprobación del PR #120.

Se generó y aplicó correctamente la migración de unión
0015_merge_20261214_1843, conservando las funcionalidades
de beneficiarios, comprobantes y reserva de horas.

### Evidencia 20. Pruebas automatizadas posteriores a la integración

Se actualizaron las pruebas de creación de solicitudes
para titulares y familiares, incorporando la validación
de la redirección al comprobante correspondiente.

Posteriormente, se ejecutaron las pruebas generales
del proyecto.

| Resultado | Cantidad |
|---|---:|
| Pruebas ejecutadas | 180 |
| Pruebas aprobadas | 180 |
| Pruebas fallidas | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |

Resultado: Aprobado.

![Pruebas del comprobante](../../60_pruebas_corregidas_comprobante.png)

![Pruebas generales](../../61_pruebas_generales_180_aprobadas.png)

### Evidencia 21. Integración de comprobantes y reserva de horas

Se comprobó la visualización simultánea de las opciones
Ver comprobante y Reservar hora desde Mis solicitudes.

Resultado: Aprobado.

![Integración de funcionalidades](../../62_integracion_comprobante_reserva_hora.png)

### Evidencia 22. Comprobante de solicitud aprobada

Se verificó que una solicitud posteriormente aprobada
permite consultar su comprobante de recepción con el
estado inicial Recibida.

Resultado: Aprobado.

![Comprobante de solicitud aprobada](../../63_comprobante_solicitud_aprobada.png)

### Evidencia 23. Acceso a la reserva de horas

Se comprobó que una solicitud aprobada permite acceder
al módulo de reserva e identificar al profesional asignado.

Durante la prueba no existían horarios disponibles para
completar una reserva.

Resultado: Acceso aprobado. Confirmación de reserva pendiente.

![Acceso a reserva](../../64_acceso_reserva_hora.png)

### Alcance del modelo de beneficiarios familiares

De acuerdo con la aclaración del cliente y la coordinación
con la responsable de integración, se mantiene el modelo
actual de beneficiarios familiares para esta entrega.

Se conserva la normalización del RUT y la reutilización
de beneficiarios registrados por el mismo titular.

Como limitación conocida, si ambos padres registran al
mismo hijo, pueden existir registros independientes
asociados a titulares diferentes.

No se establece una restricción global de unicidad del RUT
para los beneficiarios familiares.

### Aspectos pendientes

- Coordinar la disponibilidad de las cuatro áreas oficiales
  de atención en los distintos entornos.
- Confirmar la disponibilidad de las áreas sin profesionales
  asociados.
- Completar la revisión final de la integración mediante
  el PR #121.

### Estado actualizado de la HU03

Funcionalidades principales implementadas y validadas.
Pendiente de completar la verificación de disponibilidad
de las cuatro áreas oficiales.

Se comprobó el registro de solicitudes para titulares
y familiares, la validación de documentos adjuntos,
la generación automática del comprobante y la protección
de los comprobantes entre titulares.

La integración local finalizó con 180 pruebas automatizadas
aprobadas de un total de 180 ejecutadas.