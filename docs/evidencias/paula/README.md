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

