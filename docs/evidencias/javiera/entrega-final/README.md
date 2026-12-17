# Evidencias de la entrega final – Javiera

**Rol en el proyecto:** módulo del profesional (solicitudes asignadas, atenciones, disponibilidad y calendario) y reserva de hora del solicitante.
**Rama de trabajo:** `fix/calendario-atenciones-final` · **Pull request:** #120
**Fecha:** 15/12/2026

Este registro reemplaza al del 04/12/2026 (`docs/evidencias/javiera/README.md`), que muestra el avance a esa fecha. Las tareas que ahí aparecían como pendientes ya están terminadas y comprobadas.

## Requerimientos y tareas

| Requerimiento o tarea | Estado |
|---|---|
| HU07 / RF11 y RF12: solicitudes asignadas y contacto con el solicitante | Terminada |
| HU08 / RF15 y RF16: registrar y consultar atenciones realizadas | Terminada |
| RNF02: solo el profesional asignado ve el detalle de la solicitud | Terminada |
| Disponibilidad de los profesionales y calendario (CU51 a CU53) | Terminada |
| El solicitante selecciona una hora disponible (CU54) y puede cambiarla (CU57) | Terminada |
| Evitar reservas duplicadas | Terminada |
| Confirmar si la atención se realizó (CU55) o registrar que no se realizó (CU56) | Terminada |
| Casos de uso actualizados (`docs/uml/`) y manual de uso (`docs/manual/`) | Terminada |
| Observaciones de las revisiones de Sofía (13 y 14/12) y rama actualizada con main | Terminada |

## Registro de pruebas

Usuarios de prueba: `prueba.profesional1` (profesional), `demo.solicitante` (solicitante), `prueba.profesional2` (otro profesional) y una cuenta de administración para el panel del coordinador.

| N° | Actividad | Resultado esperado | Resultado | Evidencia |
|---|---|---|---|---|
| 1 | Entrar como profesional a «Solicitudes asignadas» | Grupos *Por confirmar*, *Agendadas* (con Hoy/Mañana) y *Esperando reserva* plegado | Aprobada | `01_profesional_solicitudes_asignadas.png` |
| 2 | Abrir una solicitud con hora agendada | Datos, motivo, contacto y la atención con *Cambiar fecha u hora* | Aprobada | `02_profesional_detalle_agendada.png` |
| 3 | Abrir una solicitud cuya fecha ya pasó | Pregunta si se realizó, con *Sí, se realizó* y *No se realizó* | Aprobada | `03_profesional_detalle_por_confirmar.png` |
| 4 | Presionar *No se realizó* | La solicitud vuelve a *Esperando reserva* para que la persona reserve otra hora | Aprobada | `04_profesional_no_se_realizo.png` |
| 5 | Abrir «Historial de atenciones» y desplegar las anuladas | Solo atenciones realizadas; abajo, cada anulada dice *Anulada* o *No realizada* | Aprobada | `05_profesional_historial.png` |
| 6 | Editar una atención realizada | Formulario con fecha, hora y tipo; solo acepta fechas pasadas | Aprobada | `06_profesional_editar_atencion_realizada.png` |
| 7 | «Mi disponibilidad» | Agenda del día con citas y horas libres, y los horarios de atención | Aprobada | `07_profesional_agenda_dia.png` |
| 8 | Agendar un caso excepcional (*Agéndala tú*) | Solo aparecen horas libres dentro de los horarios del profesional | Aprobada | `08_profesional_agendar_caso_excepcional.png` |
| 9 | Entrar como solicitante a «Mis solicitudes» | Columna *Hora de atención* con *Reservar hora* o *Esperando asignación* | Aprobada | `09_solicitante_mis_solicitudes.png` |
| 10 | Presionar *Reservar hora* y elegir día y hora | Días de las próximas dos semanas y solo horas libres | Aprobada | `10_solicitante_elige_hora.png` |
| 11 | Presionar *Confirmar reserva* | *Tu hora quedó reservada* y opción *Cambiar hora* | Aprobada | `11_solicitante_hora_reservada.png` |
| 12 | Entrar como profesional | La reserva aparece en *Agendadas* | Aprobada | `12_profesional_ve_la_reserva.png` |
| 13 | Otro profesional abre la solicitud por la dirección | Página no encontrada (404) | Aprobada | `13_otro_profesional_sin_acceso.png` |
| 14 | Panel del coordinador (issue #113) | La solicitud muestra la fecha y hora de atención y dice *agendada* | Aprobada | `14_coordinador_ve_la_cita.png` |
| 15 | Abrir la reserva después de la fecha, sin confirmación del profesional | Dice que la profesional está confirmando si se realizó, no *Realizada*, y no permite cambiar la hora | Aprobada | `15_solicitante_reserva_por_confirmar.png` |
| 16 | Pruebas automáticas del proyecto en Docker, con la rama actualizada con main (`docker compose run --rm maintenance python manage.py test applications`) | Todas pasan | 171 pruebas OK (commit `e106152`) | — |

También se revisó, sin captura aparte porque las pantallas son las mismas: confirmar *Se realizó* desde la lista, la vista Semana de la agenda, la hora reservada en «Mis solicitudes» (con *Cambiar*), el detalle del coordinador y la etiqueta *Por confirmar* en «Mis solicitudes» y en el panel del coordinador.

## Pruebas automáticas agregadas en esta entrega

- Reserva de hora: horas libres según los horarios, no permite horas ocupadas ni fuera del horario, cambiar la hora actualiza la misma atención, otro solicitante no puede ver la reserva (`tests_reserva.py`).
- Por confirmar: el solicitante no ve *Realizada* hasta que el profesional confirma, y no puede cambiar una hora que ya pasó (`tests_reserva.py`).
- Agendar desde el profesional: no permite dos atenciones que se crucen y no permite agendar sin horarios configurados (`tests_navegacion.py`).
- Historial: distingue *No realizada* de *Anulada* (`tests_navegacion.py`).
- Issue #113: un coordinador de área normal (con los permisos de su rol) ve las citas de su área; uno de otra área no las ve y un profesional no entra al panel (`tests_cita_coordinador.py`).
- Permisos: otro profesional no puede confirmar una atención ni marcarla como no realizada (`tests_navegacion.py`).

## Revisiones y coordinación con el equipo

| Aporte | Resultado |
|---|---|
| Validación del PR #114 (seguridad y Docker) con una instalación desde cero | Observaciones enviadas; Sofía las corrigió en el PR #117 |
| Revisión del PR #117 | Aprobado después de probar la instalación y las pruebas |
| Revisión del PR #124 (configuración de correo SMTP) | Aprobado. Se comprobó la configuración en modo consola, STARTTLS y SSL con datos ficticios, el rechazo de configuraciones incompletas y el envío del correo de recuperación de contraseña en modo consola. No se envió ni se recibió ningún correo real: la entrega a casillas institucionales queda pendiente de las credenciales de la Fundación. Se dejaron 3 observaciones menores. |
| EP03 (issue #7), compartida con Paula | Participación individual documentada en el issue |
| Issue #113: citas que no aparecían en el panel del coordinador | Corregido en el PR #120, coordinado con Paula |
| Evidencias de las HU07 y HU08 | Textos y capturas actualizadas entregadas a Paula |
| Migraciones 0012 de ambas ramas | Acordado con Paula: ella genera la 0015 de unión después de integrar el PR #120 |

Los commits de este trabajo están en la pestaña **Commits** del PR #120.

## Notas

- Las capturas usan datos ficticios de prueba: no hay datos personales reales ni contraseñas.
- Para la evidencia 15 se cambió la fecha de la reserva en la base de datos de prueba al 11/12/2026, para simular que la fecha ya pasó sin esperar al día de la atención.
- El profesional y el solicitante usan el mismo bloqueo al reservar (`bloquear_agenda`), así dos personas no pueden tomar la misma hora al mismo tiempo. Esto se revisa en el código y en las pruebas automáticas; no tiene captura.
