# HU09 – Administrar cuentas y controlar los accesos

Requerimientos funcionales asociados: RF17 y RF18.

Prioridad: Alta.

Objetivo de la prueba: Verificar que el administrador general pueda gestionar las cuentas de los integrantes de la Fundación y que el sistema controle el acceso a las funcionalidades según el rol de cada usuario.

Resultados de las pruebas funcionales

| Prueba realizada | Resultado |
| --- | --- |
| Registro de usuarios | Aprobada |
| Consulta del listado de usuarios | Aprobada |
| Modificación de cuentas | Aprobada |
| Deshabilitación de cuentas | Aprobada |
| Restricción de creación de usuarios según el rol | Aprobada |
| Restricción de consulta de usuarios según el rol | Aprobada |
| Restricción de acceso al panel del coordinador desde el perfil profesional | Aprobada |
| Consulta de solicitudes de todas las áreas por el administrador | Aprobada parcialmente |
| Restricción de solicitudes según el área del coordinador | Pendiente de verificar |
| Restricción de acceso a solicitudes de otros profesionales | Aprobada según las evidencias de la HU07 |

Estado de la historia de usuario: Parcialmente validada.

Observaciones: Las pruebas de administración de cuentas y restricciones de acceso fueron satisfactorias. El sistema impidió que un profesional accediera a las funcionalidades administrativas y al panel del coordinador. Queda pendiente completar la validación del acceso a solicitudes según las áreas correspondientes.

Evidencias de las pruebas funcionales:

Evidencia 1. Administración de cuentas de usuarios

Se accedió al módulo «Usuarios y roles» mediante la cuenta del administrador general. El sistema mostró el listado de usuarios registrados, sus datos personales, roles y estados de cuenta, junto con las opciones de creación, edición y deshabilitación de usuarios.

Resultado: Aprobado.

Evidencia 2. Restricción de creación de usuarios

![Captura 1](captura_01.png)

Se intentó acceder directamente al formulario de creación de usuarios mediante una cuenta con el rol de profesional. El sistema denegó el acceso y mostró un mensaje indicando que únicamente el administrador general puede crear usuarios.

Resultado: Aprobado.

![Captura 2](captura_02.png)

Evidencia 3. Restricción de consulta de usuarios

Se intentó acceder directamente al listado de usuarios mediante una cuenta con el rol de profesional. El sistema denegó el acceso y mostró un mensaje indicando que únicamente el administrador general puede consultar usuarios.

Resultado: Aprobado.

![Captura 3](captura_03.png)

Evidencia 4. Restricción de acceso al panel del coordinador

Se intentó acceder directamente al panel del coordinador de área mediante una cuenta con el rol de profesional. El sistema bloqueó el acceso y mostró el mensaje «403 Prohibido», confirmando que el usuario no dispone de los permisos necesarios para acceder a esta funcionalidad.

Resultado: Aprobado.

![Captura 4](captura_04.png)
