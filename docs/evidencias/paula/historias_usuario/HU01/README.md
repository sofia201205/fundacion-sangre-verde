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
| Registro público de beneficiarios | No aprobado |

Estado de la historia de usuario: Parcialmente implementada.

Observaciones: Las pruebas de autenticación y gestión administrativa de usuarios fueron satisfactorias. Sin embargo, aunque la plataforma presenta la opción «Crear cuenta», no fue posible completar el registro público de beneficiarios. Además, algunos mensajes de validación aparecen en inglés.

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
