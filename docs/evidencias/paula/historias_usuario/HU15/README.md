# HU15 – Consultar y encontrar permutas compatibles

RF relacionados: RF30, RF31, RF32 y RF33.

Prioridad: Media.

Objetivo: Verificar que el sistema permita consultar solicitudes de permuta aprobadas, identificar coincidencias entre funcionarios y facilitar el contacto entre solicitantes compatibles.

Resultados de las pruebas funcionales

| Funcionalidad evaluada | Resultado |
| --- | --- |
| Consulta de solicitudes aprobadas | Aprobada |
| Visualización de ciudad de origen, destino, grado y fecha de publicación | Aprobada |
| Registro de dos solicitudes con destinos recíprocos | Aprobada |
| Detección automática de coincidencias | No comprobada |
| Registro automático de coincidencias en Django | No generado durante la prueba |
| Acceso a información de contacto entre solicitantes | No disponible en la vista evaluada |
| Notificación por correo electrónico de coincidencias | Pendiente de verificar |
| Consulta desde el rol específico de funcionario | Pendiente de verificar |

Estado de la historia de usuario: Parcialmente validada.

Observaciones: El sistema permite visualizar las solicitudes de permuta aprobadas y sus datos principales. Durante las pruebas se registraron dos solicitudes con ciudades de origen y destino recíprocas, Coquimbo-Santiago y Santiago-Coquimbo. Sin embargo, no se generaron coincidencias automáticas en el panel administrativo ni se identificaron

Evidencia 1. Registro de solicitudes con destinos recíprocos

Se registraron dos solicitudes de permuta correspondientes a usuarios diferentes, con ciudades de origen y destino recíprocas: Coquimbo-Santiago y Santiago-Coquimbo. Se comprobó su almacenamiento en el panel administrativo de Django.

Resultado: Aprobado.

![Captura 1](captura_01.png)

Evidencia 2. Verificación de coincidencias automáticas

Se revisó el apartado de coincidencias de permutas en el panel administrativo de Django. A pesar de existir dos solicitudes aprobadas con destinos recíprocos, no se encontraron coincidencias registradas automáticamente durante la prueba.

Resultado: No comprobado. Queda pendiente verificar la detección automática mediante el flujo completo del funcionario.

![Captura 2](captura_02.png)

Evidencia 3. Visualización de solicitudes aprobadas

Se comprobó que ambas solicitudes de permuta aprobadas aparecen en el Banco de Permutas Institucionales, mostrando la ciudad de origen, destino, grado y fecha de publicación. Sin embargo, no se identificaron opciones para consultar coincidencias ni acceder a los datos de contacto de los solicitantes.

Resultado: Parcialmente aprobado.

![Captura 3](captura_03.png)
