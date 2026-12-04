# HU02 – Consultar y actualizar los datos personales

Requerimiento funcional asociado: RF19.

Prioridad: Alta.

Objetivo de la prueba: Verificar que el beneficiario pueda consultar y actualizar los datos personales asociados a su cuenta.

Resultados de las pruebas funcionales

| Prueba | Resultado |
| --- | --- |
| Consulta de datos personales | No verificable |
| Actualización de datos personales | No verificable |
| Almacenamiento de las modificaciones | No verificable |
| Uso de datos actualizados en solicitudes posteriores | No verificable |

Estado de la historia de usuario: Validación bloqueada.

Observaciones: No fue posible acceder a una cuenta de beneficiario debido a las dificultades encontradas en el registro público. Asimismo, el formulario administrativo de creación de usuarios únicamente presenta los roles de administrador general, coordinador de área y profesional.

Por lo tanto, no fue posible comprobar los criterios de aceptación de esta historia de usuario.

Evidencias de las pruebas funcionales

![Captura 1](captura_01.png)

Evidencia 1. Verificación de roles disponibles

Se revisó el formulario administrativo de registro de usuarios para comprobar la posibilidad de crear una cuenta de beneficiario. El sistema únicamente presenta los roles de administrador general, coordinador de área y profesional.

Resultado: No fue posible crear una cuenta de beneficiario mediante el formulario administrativo.

![Captura 2](captura_02.png)

Evidencia 2. Revisión del panel de solicitudes

Se accedió al panel de solicitudes de atención desde la cuenta del administrador. En esta pantalla no se encontró una opción para consultar o actualizar los datos personales del beneficiario.

Resultado: No verificable desde el perfil administrativo.

![Captura 3](captura_03.png)

Evidencia 3. Restricción de acceso sin autenticación

Se intentó acceder al módulo de solicitudes sin iniciar sesión. El sistema redirigió al usuario al formulario de autenticación. Debido a que no se dispone de una cuenta de beneficiario, no fue posible continuar con la validación de sus datos personales.

Resultado: Validación bloqueada.
