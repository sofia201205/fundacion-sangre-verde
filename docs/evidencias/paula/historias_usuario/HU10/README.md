# HU10 – Presentar una postulación de voluntariado

Requerimientos funcionales asociados: RF20 y RF21.

Prioridad: Alta.

Objetivo de la prueba: Verificar que una persona interesada en participar como voluntaria pueda completar el formulario de postulación, adjuntar los documentos solicitados y enviar correctamente su información a la Fundación.

Resultados de las pruebas funcionales

| Prueba realizada | Resultado |
| --- | --- |
| Disponibilidad del formulario de postulación | Aprobada |
| Ingreso de datos personales | Aprobada |
| Selección del área de interés | Aprobada |
| Ingreso de antecedentes generales y motivación | Aprobada |
| Carga del certificado de antecedentes | Aprobada |
| Carga del certificado de título profesional | Aprobada |
| Carga del currículum vitae | Aprobada |
| Envío y confirmación de la postulación | Aprobada |
| Almacenamiento de los datos personales | Aprobada |
| Registro de los documentos asociados a la postulación | Aprobada |

Estado de la historia de usuario: Parcialmente validada.

Observaciones: El sistema permitió completar y enviar correctamente una postulación de voluntariado utilizando datos ficticios. Mediante el panel administrativo de Django se comprobó que la información quedó registrada con estado Pendiente y que los tres documentos quedaron asociados a la postulación. No se verificó la apertura individual de los archivos ni la validación ante la ausencia de documentos obligatorios.

Evidencias de las pruebas funcionales:

Evidencia 1. Formulario de postulación de voluntariado

Se accedió al formulario público de postulación de voluntariado. Se verificó que el sistema dispone de los campos correspondientes a nombres, apellidos, RUT, correo electrónico, teléfono, área de interés, antecedentes generales y motivación para postular.

Resultado: Aprobado.

![Captura 1](captura_01.png)

Evidencia 2. Documentos obligatorios

Se verificó que el formulario dispone de campos para adjuntar el certificado de antecedentes, el certificado de título profesional y el currículum vitae. Además, el sistema informa los formatos permitidos y el tamaño máximo de 10 MB por archivo.

Resultado: Aprobado.

![Captura 2](captura_02.png)

Evidencia 3. Formulario completado y documentos adjuntos

Se completó el formulario de postulación utilizando datos ficticios y se adjuntaron los tres documentos solicitados. El sistema permitió ingresar la información y seleccionar los archivos correspondientes.

Resultado: Aprobado.

![Captura 3](captura_03.png)

Evidencia 4. Confirmación de envío exitoso

Una vez completado el formulario y adjuntados los documentos solicitados, se envió la postulación. El sistema mostró un mensaje de confirmación, indicando que la postulación fue recibida correctamente.

Resultado: Aprobado.

![Captura 4](captura_04.png)

Evidencia 5. Registro de la postulación y sus datos

Se ingresó al panel administrativo de Django y se consultó la postulación de Camila Prueba Voluntariado. Se comprobó que los datos personales, el área de interés, los antecedentes generales y la motivación quedaron almacenados correctamente, con estado Pendiente.

Resultado: Aprobado.

![Captura 5](captura_05.png)

Evidencia 6. Registro de los documentos adjuntos

Se accedió a la sección de documentos de postulaciones del panel administrativo de Django. Se comprobó que el certificado de antecedentes, el certificado de título profesional y el currículum vitae quedaron registrados y asociados correctamente a la postulación de Camila Prueba Voluntariado.

Resultado: Aprobado.

![Captura 6](captura_06.png)
