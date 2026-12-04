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
