# HU01 – Registrarse e iniciar sesión en la plataforma

Requerimientos funcionales asociados: RF01, RF02 y RF39.

Prioridad: Alta.

Objetivo de la prueba: Verificar el funcionamiento del registro de usuarios, la autenticación, la validación de datos y las restricciones de acceso a la plataforma Fundación Sangre Verde.

Resultados de las pruebas funcionales

| Prueba realizada | Resultado |
| --- | --- |
| Inicio de sesión con credenciales correctas | Aprobada |
| Inicio de sesión con credenciales incorrectas | Aprobada |
| Cierre de sesión | Aprobada |
| Creación de usuarios por el administrador | Aprobada |
| Restricción de acceso según el rol | Aprobada |
| Deshabilitación de usuarios | Aprobada |
| Bloqueo de acceso a cuentas deshabilitadas | Aprobada |
| Edición de usuarios | Aprobada |
| Validación de campos obligatorios | Aprobada |
| Validación de RUT y correo duplicados | Aprobada |
| Registro público de funcionario solicitante | Aprobada |
| Registro público como familiar | Pendiente de verificar |
| Registro de cuenta pendiente de habilitación | Aprobada |
| Bloqueo de acceso antes de la habilitación | Aprobada |
| Habilitación administrativa desde la plataforma | Aprobada |
| Sincronización de cuentas desde la plataforma | Aprobada |
| Inicio de sesión posterior a la habilitación | Aprobada |

Estado de la historia de usuario: Parcialmente validada.

Observaciones: Durante las pruebas iniciales se identificaron
dificultades para completar el registro público de usuarios.

En la nueva validación realizada el 14/12/2026 se comprobó
el funcionamiento del registro público de un funcionario
solicitante, la creación de una cuenta pendiente de aprobación,
el bloqueo de acceso previo a su habilitación y el posterior
inicio de sesión exitoso.

Asimismo, se verificó que la habilitación desde el módulo
Usuarios y roles sincroniza correctamente el estado de la
cuenta de la aplicación y la cuenta de autenticación de Django.

Se mantiene como observación técnica la inconsistencia
detectada al modificar manualmente el estado de cuenta desde
el administrador de Django, además de la presencia de algunos
mensajes de validación en inglés identificados anteriormente.

Queda pendiente verificar el registro público seleccionando
la categoría Familiar y completar la revisión de los
criterios de aceptación restantes.

Evidencias de las pruebas funcionales:

![Captura 1](captura_01.png)

Evidencia 1. Inicio de sesión con credenciales correctas

Se ingresaron credenciales válidas y el sistema permitió acceder correctamente al panel correspondiente al rol del usuario.

Resultado: Aprobado.

![Captura 2](captura_02.png)

Evidencia 2. Inicio de sesión con credenciales incorrectas

Se intentó iniciar sesión con credenciales incorrectas. El sistema rechazó el acceso y mostró un mensaje de error, impidiendo el ingreso a la plataforma.

Resultado: Aprobado.

Evidencia 3. Cierre de sesión

![Captura 3](captura_03.png)

Se seleccionó la opción «Cerrar sesión» y el sistema finalizó correctamente la sesión del usuario, mostrando nuevamente la opción de inicio de sesión en la página pública.

Resultado: Aprobado.

En esta imagen se observa el usuario registrado, su rol de coordinador de área y su estado Activo.

![Captura 4](captura_04.png)

Evidencia 4. Creación de usuarios por el administrador

Se registró un nuevo usuario con el rol de coordinador de área. El sistema guardó correctamente sus datos y mostró la cuenta en el listado de usuarios con estado activo.

Resultado: Aprobado.

![Captura 5](captura_05.png)

Evidencia 5. Restricción de acceso según el rol

Se intentó acceder al formulario de creación de usuarios utilizando una cuenta con el rol de coordinador de área. El sistema denegó el acceso, confirmando que únicamente el administrador general tiene permisos para crear usuarios.

Resultado: Aprobado.

Captura 1: Confirmación de deshabilitación.

![Captura 6](captura_06.png)

Captura 2: Usuario deshabilitado correctamente.

![Captura 7](captura_07.png)

Evidencia 6. Deshabilitación de usuarios

El administrador seleccionó la opción «Deshabilitar» y confirmó la acción. El sistema actualizó correctamente el estado de la cuenta de «Activo» a «Deshabilitado».

Resultado: Aprobado.

![Captura 8](captura_08.png)

Evidencia 7. Bloqueo de acceso a cuentas deshabilitadas

Se intentó iniciar sesión con la cuenta del coordinador previamente deshabilitada. El sistema rechazó el acceso y mostró un mensaje de error, impidiendo el ingreso a la plataforma.

Resultado: Aprobado.

En esta imagen aparece el nombre actualizado Usuario Editado, confirmando que los cambios se guardaron correctamente.

![Captura 9](captura_09.png)

Evidencia 8. Edición de usuarios

El administrador accedió al formulario de edición y modificó el nombre del usuario registrado de «Usuario» a «Usuario Editado». El sistema guardó correctamente los cambios y actualizó la información en el listado de usuarios.

Resultado: Aprobado.

En esta captura se observa que el formulario vuelve al campo obligatorio «Rol» sin completar el registro.

![Captura 10](captura_10.png)

Evidencia 9. Validación de campos obligatorios

Se intentó registrar un usuario dejando los campos obligatorios vacíos. El formulario impidió continuar con el registro y dirigió al administrador hacia los campos pendientes de completar.

Resultado: Aprobado.

En esta imagen aparecen los dos mensajes de error que confirman que el RUT y el correo ya existen.

![Captura 11](captura_11.png)

Evidencia 10. Validación de RUT y correo duplicados

Se intentó registrar un nuevo usuario utilizando un RUT y un correo electrónico previamente registrados. El sistema detectó ambos datos duplicados, mostró los mensajes de validación correspondientes e impidió la creación de la cuenta.

Resultado: Aprobado.

![Captura 12](captura_12.png)

Evidencia 11. Registro público de beneficiarios

Se verificó que la plataforma presenta la opción «Crear cuenta» en la pantalla de inicio de sesión. Sin embargo, al intentar utilizar esta funcionalidad, no fue posible completar el registro de un nuevo beneficiario.

Resultado: No aprobado.

Observación: Se encuentra pendiente el funcionamiento del registro público de beneficiarios.


## Actualización de pruebas funcionales – 14/12/2026

Las siguientes pruebas complementan los resultados iniciales
y permiten actualizar la evaluación del registro público
de usuarios.

### Evidencia 12. Acceso al formulario de registro público

Se comprobó que la plataforma permite acceder al formulario
de registro desde la opción «Crear mi cuenta».

Resultado: Aprobado.

![Formulario de registro público](../../45_formulario_registro_publico.png)

### Evidencia 13. Registro exitoso de solicitante

Se completó el formulario utilizando datos ficticios y
seleccionando la categoría Carabinero activo.

El sistema confirmó el registro e informó que la cuenta
quedaría pendiente de habilitación administrativa.

Resultado: Aprobado.

![Registro exitoso](../../46_registro_publico_exitoso.png)

### Evidencia 14. Restricción de acceso antes de la aprobación

Se intentó iniciar sesión con la cuenta recién registrada.
El sistema impidió el acceso mientras permanecía deshabilitada.

Resultado: Aprobado.

![Bloqueo de cuenta pendiente](../../47_bloqueo_cuenta_pendiente.png)

### Evidencia 15. Verificación del estado inicial de la cuenta

Mediante una consulta en la base de datos local se comprobó
que el usuario fue registrado con el rol Solicitante y su
cuenta permanecía deshabilitada.

Resultado: Aprobado.

![Cuenta deshabilitada](../../48_validacion_cuenta_deshabilitada.png)

### Evidencia 16. Inconsistencia de habilitación desde Django

Se identificó que la modificación manual del estado de
cuenta desde el administrador de Django no sincronizó
el estado de la cuenta de autenticación.

La cuenta de la aplicación presentaba estado_cuenta=True,
mientras que la cuenta de autenticación mantenía is_active=False.

Resultado: Inconsistencia detectada.

![Inconsistencia de habilitación](../../49_inconsistencia_habilitacion_cuenta.png)

### Evidencia 17. Deshabilitación desde la plataforma

Se utilizó el módulo Usuarios y roles para deshabilitar
la cuenta de prueba.

Resultado: Aprobado.

![Cuenta deshabilitada desde la plataforma](../../50_cuenta_deshabilitada_panel_fundacion.png)

### Evidencia 18. Habilitación administrativa

Se habilitó la cuenta mediante el módulo Usuarios y roles.
El sistema actualizó su estado a Activo.

Resultado: Aprobado.

![Cuenta habilitada](../../51_cuenta_habilitada_panel_fundacion.png)

### Evidencia 19. Sincronización de cuentas

Se comprobó mediante una consulta que los campos
estado_cuenta e is_active presentaban el valor True
después de la habilitación desde la plataforma.

Resultado: Aprobado.

![Sincronización de cuenta](../../52_sincronizacion_cuenta_habilitada.png)

### Evidencia 20. Inicio de sesión después de la habilitación

Se inició sesión correctamente con la cuenta habilitada.
El sistema permitió acceder al panel correspondiente
al perfil Solicitante.

Resultado: Aprobado.

![Inicio de sesión exitoso](../../53_inicio_sesion_cuenta_habilitada.png)

### Conclusión de la actualización

Se comprobó el funcionamiento del registro público de
funcionarios solicitantes y del proceso de habilitación
administrativa mediante la interfaz de la Fundación.

La prueba inicial de registro público que figuraba como
no aprobada se conserva como antecedente histórico.

Se recomienda gestionar las habilitaciones desde el módulo
Usuarios y roles y revisar la sincronización de estados
cuando se realizan modificaciones desde el administrador
de Django.¿