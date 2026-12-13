\# Evidencias individuales - Paula Orrego



\## 1. Información general



\- Proyecto: Fundación Sangre Verde.

\- Fecha: 04/12/2026.

\- Responsable: Paula Orrego.

\- Módulo: Coordinador de solicitudes.

\- Rama: fix/coordinador-solicitudes.



\## 2. Modificaciones realizadas



\- Reemplazo de las tarjetas de solicitudes por una tabla.

\- Incorporación de paginación de 10 solicitudes por página.

\- Visualización del total de solicitudes registradas.

\- Incorporación de la fecha y hora de atención.

\- Simplificación de la interfaz del listado de solicitudes.

\- Eliminación del botón redundante de solicitudes para asignar.

\- Conservación del acceso al detalle y a las notificaciones.

\- Actualización de la rama con los últimos cambios de main.



\## 3. Archivos modificados



\- applications/solicitudes/views.py

\- applications/solicitudes/templates/solicitudes/coordinador\_lista.html

\- applications/solicitudes/templates/solicitudes/solicitud\_detalle.html



\## 4. Pruebas realizadas



| Fecha | Prueba | Resultado |

|---|---|---|

| 04/12/2026 | Visualización del listado en formato de tabla | Aprobada |

| 04/12/2026 | Acceso al detalle de una solicitud | Aprobada |

| 04/12/2026 | Visualización del estado de la solicitud | Aprobada |

| 04/12/2026 | Visualización de solicitud sin cita registrada | Aprobada |

| 04/12/2026 | Visualización de la paginación con una solicitud | Aprobada |

| 04/12/2026 | Acceso a la sección de notificaciones | Aprobada |

| 04/12/2026 | Comprobación del sistema mediante Django check | Sin errores |

| 04/12/2026 | Comprobación de migraciones | Sin migraciones pendientes |

| 04/12/2026 | Integración de los cambios de main | Sin conflictos |



\## 5. Actividades pendientes



\- Verificar la paginación con más de 10 solicitudes.

\- Completar las pruebas de acceso por área.

\- Verificar la descarga de documentos adjuntos.

\- Comprobar la integración con el calendario y la reserva de citas.

\- Revisar la unificación de las acciones de aprobación y asignación.

\- Actualizar las historias de usuario correspondientes junto con Belén.

\- Revisar la corrección de la columna fecha\_revision, realizada manualmente en la base de datos local de pruebas.



\## 6. Control de versiones



Se realizaron commits individuales y se subieron las modificaciones a la rama fix/coordinador-solicitudes.



Se creó un Pull Request hacia main, dejando a Sofía como revisora para coordinar la integración.



\## 7. Conclusión



Se completaron las actividades prioritarias correspondientes al 4 de diciembre: implementación de la tabla de solicitudes y paginación.



Las modificaciones permiten visualizar la información de manera más ordenada y simplificar la navegación del módulo del coordinador.



Las funcionalidades pendientes serán verificadas durante las siguientes etapas de desarrollo e integración.

## 8. Actualización de avances - 13/12/2026

- Responsable: Paula Orrego.
- Rama: fix/solicitudes-finales.
- Módulo: Gestión de solicitudes de atención.

### 8.1. Modificaciones realizadas

- Incorporación de solicitudes para titulares y familiares.
- Registro de los datos personales del beneficiario.
- Validación de campos obligatorios y RUT del familiar.
- Corrección de mensajes de validación duplicados.
- Integración del beneficiario registrado con la asignación profesional.

### 8.2. Pruebas funcionales

| Prueba | Resultado |
|---|---|
| Creación de solicitud para titular | Exitosa |
| Creación de solicitud para familiar | Exitosa |
| Validación de campos obligatorios | Exitosa |
| Validación de RUT inválido | Exitosa |
| Aprobación de solicitud | Exitosa |
| Asignación profesional a familiar | Exitosa |
| Prevención de registros duplicados de asignación | Exitosa |
| Filtro de solicitudes pendientes de asignación | Exitosa |
| Notificación de aprobación | Exitosa |
| Visualización de solicitud por el profesional | Exitosa |
| Rechazo de solicitud | Exitosa |
| Notificación de rechazo | Exitosa |
| Descarga autorizada de documentos | Exitosa |
| Bloqueo de descarga no autorizada | Exitosa |
| Restricción de solicitudes por área | Exitosa |
| Bloqueo de acceso directo a otra área | Exitosa |

### 8.3. Pruebas automatizadas

- Verificación de Django: sin errores.
- Módulo de solicitudes: 19 de 19 pruebas exitosas.
- Pruebas generales: 27 de 28 exitosas.
- Se detectó una prueba fallida del módulo de usuarios relacionada con el texto del enlace de administración.
- Resultados obtenidos antes de la última corrección del mensaje de validación del RUT.

### 8.4. Evidencias

Las capturas de las pruebas funcionales y automatizadas se encuentran en esta carpeta, numeradas desde la evidencia 05 hasta la 26.

### 8.5. Pendientes de integración

- Revisar los permisos automáticos del coordinador. Durante las pruebas se asignaron temporalmente permisos en la base de datos local.
- Coordinar la migración 0012_solicitud_beneficiario_registrado.py con las migraciones de Javiera.
- Verificar la integración con el módulo de citas.
- Revisar la prueba fallida del módulo de usuarios.
- Repetir las pruebas automatizadas después de las últimas correcciones y de la integración.
- Validar la paginación con más de 10 solicitudes.
- Crear el Pull Request sin fusionarlo hasta recibir la aprobación correspondiente.

### 8.6. Conclusión

Las pruebas funcionales realizadas permiten verificar el flujo de solicitudes para titulares y familiares, incluyendo su aprobación, rechazo, asignación profesional, notificaciones y restricciones de acceso.

La integración definitiva queda pendiente de la revisión de migraciones, permisos y pruebas generales del equipo.