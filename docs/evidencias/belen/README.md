Prueba 01 — RF01: Registrar cuenta de beneficiario

Requisito evaluado: RF01 — Registrar cuenta de beneficiario.

Tipo de usuario: Carabinero activo.

Objetivo: Comprobar que un beneficiario pueda completar el formulario de registro y solicitar la creación de una cuenta.

Resultado esperado: El sistema debe permitir ingresar los datos requeridos, validar la información y registrar la solicitud de cuenta cuando los datos sean correctos.

Resultado obtenido: Al completar el formulario con datos válidos y seleccionar “Crear mi cuenta”, el sistema muestra el mensaje “¡Registro exitoso!” e indica que la solicitud de registro se realizó correctamente. Además, informa que la cuenta queda pendiente de habilitación por parte del administrador.

Estado: Cumple


Prueba 02 — RF02: Iniciar sesión en la plataforma

Requisito evaluado: RF02 — Iniciar sesión en la plataforma.

Tipo de usuario: Carabinero activo con cuenta pendiente de habilitación.

Resultado esperado: Impedir el inicio de sesión de una cuenta pendiente de aprobación.

Resultado obtenido: El sistema rechazó el acceso y mostró un mensaje indicando que la cuenta no pudo iniciar sesión y que podría encontrarse pendiente de aprobación.

Estado: Cumple.


Prueba 03 — RF24: Consultar cómo aportar

Requisito evaluado: RF24 — Consultar cómo aportar.

Tipo de usuario: Visitante sin iniciar sesión.

Resultado esperado: El visitante debe poder acceder a la sección “Haz tu aporte” sin iniciar sesión, consultar los datos bancarios, copiar dichos datos, conocer las modalidades de aporte único y mensual, y recibir información de que la plataforma no procesa pagos.

Resultado obtenido: La sección “Haz tu aporte” es accesible sin iniciar sesión. Se muestran los datos bancarios, las modalidades de aporte único y mensual y se informa que la plataforma no procesa pagos. Al seleccionar “Copiar datos”, el sistema muestra el mensaje “Datos copiados” y entrega los datos bancarios correspondientes.

Estado: Cumple.

Evidencias:*
- `capturas/RF24_01_datos_copiados.png` — Datos bancarios copiados correctamente desde la sección “Haz tu aporte”.


Prueba 04 — RF25: Registrar aportante mensual

Requisito evaluado: RF25 — Registrar aportante mensual.

Tipo de usuario: Visitante sin iniciar sesión.

Resultado esperado: El sistema debe permitir registrar los datos del aportante mensual y evitar que un mismo correo electrónico sea registrado nuevamente.

Resultado obtenido: Al ingresar datos válidos y aceptar el tratamiento de datos, el sistema confirmó el registro del aportante mensual mediante el mensaje “¡Registro exitoso! Recibirás un recordatorio mensual con los datos bancarios.” Al intentar registrar nuevamente el mismo correo electrónico, el sistema informó que el correo ya estaba registrado para recibir recordatorios.

Estado: Cumple.

Evidencias:

capturas/RF25_01_registro_aportante_exitoso.png — Registro exitoso de aportante mensual.

capturas/RF25_02_correo_duplicado.png — El sistema detecta que el correo ya está registrado.

## Prueba 05 — RF16: Consultar historial de atenciones

**Requisito evaluado:** RF16 — Consultar historial de atenciones.

**Tipo de usuario:** Profesional.

**Resultado esperado:** El profesional debe poder consultar las atenciones realizadas y visualizar la fecha, hora, persona atendida y tipo de atención.

**Resultado obtenido:** El sistema permite acceder a la sección “Atenciones realizadas”, pero actualmente muestra 0 atenciones registradas, por lo que no fue posible comprobar la visualización de los datos de una atención realizada.

**Estado:** No comprobable con los datos disponibles.

**Evidencias:**
- `capturas/RF16_01_historial_sin_atenciones.png` — Sección de historial sin atenciones registradas.

## Prueba 06 — RF20: Registrar postulación de voluntariado

**Requisito evaluado:** RF20 — Registrar postulación de voluntariado.

**Tipo de usuario:** Visitante sin iniciar sesión.

**Resultado esperado:** El sistema debe permitir completar y enviar una postulación de voluntariado solicitando nombre, apellidos, RUT, correo electrónico, teléfono, área de interés, antecedentes generales y motivación.

**Resultado obtenido:** Con los datos de prueba completos, el sistema permitió enviar la postulación y mostró el mensaje “¡Postulación enviada correctamente!”. Al realizar una segunda prueba dejando el RUT vacío, el sistema impidió continuar y mostró el mensaje “Completa este campo”.

**Estado:** Cumple.

**Evidencias:**
- `capturas/RF20_01_postulacion_exitosa.png` — Postulación enviada correctamente.
- `capturas/RF20_02_campo_obligatorio.png` — Validación de campo obligatorio.

Prueba 07 — RF21: Adjuntar documentación de voluntariado

Requisito evaluado: RF21 — Adjuntar documentación requerida para la postulación de voluntariado.

Tipo de usuario: Visitante sin iniciar sesión.

Resultado esperado: El sistema debe solicitar la documentación requerida para completar la postulación.

Resultado obtenido: El formulario solicita certificado de antecedentes, certificado de título profesional y currículum vitae. Al realizar una prueba dejando uno de los documentos obligatorios sin adjuntar, el sistema impidió enviar la postulación.

Estado: Cumple.

Evidencia:

capturas/RF21_01_documento_obligatorio.png — Validación al faltar documentación requerida.

Prueba 08 — RF24: Consultar información para realizar aportes

Requisito evaluado: RF24 — Consultar información para realizar aportes.

Tipo de usuario: Visitante sin iniciar sesión.

Resultado esperado: El sistema debe permitir consultar la información bancaria para realizar aportes y diferenciar entre aporte único y aporte mensual. También debe informar que la plataforma no procesa pagos directamente.

Resultado obtenido: La página muestra la información bancaria, las opciones de aporte único y aporte mensual, e indica que los pagos se realizan directamente mediante transferencia bancaria. El botón “Copiar datos” permite copiar la información bancaria.

Estado: Cumple.


## Evidencias de coordinación, comunicación y trazabilidad

### Actas de reuniones

Se incorporaron las actas correspondientes a las reuniones con el cliente que cuentan con transcripción disponible:

- `actas/Acta_02.md` — Segunda reunión con el cliente.
- `actas/Acta_03.md` — Tercera reunión con el cliente.
- `actas/Acta_04.md` — Cuarta reunión con el cliente.

Las actas registran los temas tratados, definiciones, acuerdos y pendientes conversados con el cliente.

### Comunicaciones con el cliente

Se incorporaron evidencias de las principales comunicaciones realizadas con Don Andrés:

- Envío del video de avance de la plataforma para su revisión.
- Confirmación relacionada con la asociación de beneficiarios familiares.
- Comunicación relacionada con los datos bancarios oficiales entregados por la Fundación.

Las evidencias se encuentran en `comunicaciones/cliente/`.

La información solicitada a la secretaria de la Fundación se mantiene pendiente de respuesta.

### Trazabilidad de requerimientos

Se incorporó una tabla de trazabilidad que relaciona los requerimientos y temas tratados con las reuniones o comunicaciones correspondientes y sus respectivas evidencias.

Esto permite respaldar las definiciones consideradas durante el desarrollo del proyecto y relacionarlas con las comunicaciones realizadas con el cliente.

### Validación con el cliente

Se documentó la coordinación y comunicación realizada con la Fundación durante el desarrollo del proyecto, incluyendo la presentación del avance de la plataforma y las definiciones obtenidas posteriormente.

### Pendientes
- Obtener información, imágenes y noticias institucionales mediante la secretaria de la Fundación, actualmente pendiente de respuesta.
- Continuar registrando nuevas definiciones o comunicaciones que puedan surgir con el cliente.
- Mantener documentada la validación y retroalimentación del cliente sobre los avances presentados.