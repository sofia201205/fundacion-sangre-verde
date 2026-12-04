# Evidencias individuales – Javiera

Rol en el proyecto: módulo del profesional (solicitudes asignadas, atenciones, disponibilidad y calendario).
Rama de trabajo: `feature/calendario-atenciones`
Fecha: 04/12/2026

## Tareas asignadas (retroalimentación de la profesora)

| Tarea | Estado |
|---|---|
| Disponibilidad de los profesionales | Terminada |
| Selección de días y horas | Terminada |
| Calendario | Terminada |
| Mostrar las citas al profesional | Terminada |
| Mejorar la navegación entre solicitudes asignadas y atenciones | Terminada |
| Actualizar casos de uso / UML | Terminada (`docs/uml/`) |
| Pruebas de lo implementado | Terminada |
| El solicitante selecciona una hora disponible | Pendiente (ver Lo que falta) |
| Seleccionar un profesional disponible | Pendiente (ver Lo que falta) |
| Evitar reservas duplicadas | Pendiente (ver Lo que falta) |

## Qué se implementó

### 1. Navegación entre solicitudes y atenciones
La profesora indicó que era confuso moverse entre «Solicitudes asignadas» y «Atenciones». Ahora cada pestaña tiene un solo propósito:

- Solicitudes asignadas muestra solo lo por atender, cada una con el botón «Abrir y atender». Arriba se explica en una línea cómo funciona.
- Cuando una solicitud se atiende, sale de la lista y pasa a «Atenciones realizadas», así no aparece dos veces. Si la atención se anula, la solicitud vuelve a la lista.
- La lista no muestra el motivo de consulta (dato sensible): solo los campos del RF11. El motivo se ve en el detalle, al que solo accede el profesional asignado (RNF02).

### 2. Detalle de la solicitud
Ordenado según los requerimientos: resumen (RF11), contacto del solicitante con botones para escribir o llamar (RF12), motivo y antecedentes marcados como confidenciales (RF05) y registro de la atención (RF15).

El registro es rápido: la persona atendida se completa sola (el beneficiario), el tipo de atención viene sugerido y el profesional solo elige la fecha y la hora. El sistema respeta la regla existente de que la fecha y la hora deben ser futuras.

### 3. Atenciones realizadas
Tabla con fecha y hora, solicitud (con enlace al detalle), persona atendida y tipo (RF16), con el botón «Editar» (CU48). Las atenciones anuladas quedan aparte en un desplegable: no se borran (CU49). En «Editar atención» hay un solo botón «Anular».

### 4. Mi disponibilidad (CU51, CU52 y CU53)
La pestaña tiene dos partes:

1. Mi agenda: calendario chico (punto en los días con citas, días sin horario en gris) y, al lado, el resumen del día o de la semana con cada hora: el nombre del paciente si hay cita (con enlace a la solicitud) o «Libre».
2. Mis horarios de atención: lista de horarios guardados con «Quitar» y formulario para agregar (varios días a la vez, desde, hasta y duración de cada cita). Un aviso explica que con estos horarios los solicitantes podrán pedir una cita y que solo verán las horas libres.

### Archivos principales
- `applications/solicitudes/views_disponibilidad.py`, `forms_disponibilidad.py`, modelo `DisponibilidadProfesional`
- `applications/solicitudes/views.py` (detalle, registro rápido, listas)
- `templates/solicitudes/solicitudes_asignadas.html`, `detalle_solicitud.html`, `historial_atenciones.html`, `editar_atencion.html`, `_campos_atencion.html`, `mi_disponibilidad.html`
- Pruebas: `tests_disponibilidad.py` y `tests_navegacion.py`
- Casos de uso: `docs/uml/` (CU51 a CU54)

## Registro de pruebas

| N° | Actividad | Resultado esperado | Resultado | Evidencia |
|---|---|---|---|---|
| 1 | Abrir «Solicitudes asignadas» | Se ven solo las solicitudes por atender, sin el motivo de consulta | Aprobada | `01_asignadas_por_atender.png` |
| 2 | Abrir una solicitud pendiente | Se ven resumen, contacto, motivo confidencial y el registro de la atención | Aprobada | `02_detalle_solicitud_pendiente.png` |
| 3 | Registrar la atención (07/12 a las 10:00, orientación familiar) | Vuelve al detalle con la atención registrada y el estado «Atendida» | Aprobada | `03_atencion_registrada.png` |
| 4 | Volver a «Solicitudes asignadas» | La solicitud atendida ya no aparece en la lista y se indica que está en «Atenciones realizadas» | Aprobada | `04_asignadas_despues_de_atender.png` |
| 5 | Abrir «Atenciones realizadas» | Se ven las atenciones vigentes con fecha, hora, solicitud, persona y tipo | Aprobada | `05_atenciones_realizadas.png` |
| 6 | Abrir «Ver atenciones anuladas» | Las atenciones anuladas aparecen aparte, sin acciones | Aprobada | `06_atenciones_anuladas.png` |
| 7 | Editar una atención | Se ve el formulario con la persona atendida fija y un solo botón «Anular» | Aprobada | `07_editar_atencion.png` |
| 8 | En «Mi disponibilidad», elegir el lunes 7 en el calendario | El resumen del día muestra cada hora con el paciente o «Libre» | Aprobada | `08_agenda_dia.png` |
| 9 | Cambiar el resumen a «Semana» | Se ven los 7 días con su horario, las citas (hora y nombre) y los espacios libres | Aprobada | `09_agenda_semana.png` |
| 10 | Agregar un horario que se cruza (lunes 12:00–14:00) | No se guarda y se muestra «Este horario se cruza con otro que ya registraste para: Lunes» | Aprobada | `10_validacion_horario_cruzado.png` |
| 11 | Agregar el sábado de 10:00 a 12:00 | El horario aparece en «Tus horarios» y el sábado pasa a ser día de atención | Aprobada | `11_horario_agregado.png` |
| 12 | Quitar el horario del sábado | Desaparece de «Tus horarios» (queda inactivo, no se borra) | Aprobada | `12_horario_quitado.png` |
| 13 | Entrar por la dirección a una solicitud asignada a otro profesional | El sistema responde «no encontrada» (404) | Aprobada | `13_privacidad_solicitud_de_otro.png` |
| 14 | Revisar «Mi disponibilidad» en celular | Todo queda en una columna y el calendario sigue viéndose como calendario | Aprobada | `14_celular_mi_disponibilidad.png` |
| 15 | Revisar el detalle de una solicitud en celular | Los cuadros quedan uno debajo del otro y se pueden usar los botones | Aprobada | `15_celular_detalle.png` |
| 16 | Pruebas automáticas (`python manage.py test applications.solicitudes`) | Todas pasan | 86 pruebas OK | — |

## Pruebas automáticas incluidas

Disponibilidad y agenda (`tests_disponibilidad.py`)
- Acceso solo para el rol Profesional; requiere iniciar sesión.
- Registrar horarios en uno o varios días; exige al menos un día.
- Rechaza: hora de término anterior a la de inicio, horario más corto que la duración y horarios que se cruzan (y en ese caso no guarda ninguno).
- Dos profesionales pueden tener el mismo horario; cada uno ve solo el suyo.
- Quitar un horario (queda inactivo); no se pueden quitar horarios de otro profesional.
- Calendario: mes pedido, navegación, punto en los días con citas, días de atención.
- Resumen del día: nombre del paciente, horas libres, horario del día y enlace a la solicitud.
- Resumen de la semana: 7 días, citas del profesional y días que no atiende.
- No muestra citas de otro profesional.
- La pantalla explica que los horarios se usan para que los solicitantes pidan citas.

Navegación y atenciones (`tests_navegacion.py`)
- El detalle ofrece registrar la atención si está pendiente y muestra la atención si ya existe.
- Registro rápido: guarda fecha, hora, persona atendida y tipo (RF15) y vuelve al detalle; sin hora no se registra.
- Una solicitud atendida sale de la lista y aparece una sola vez en «Atenciones realizadas».
- Una atención anulada devuelve la solicitud a la lista.
- La lista no muestra el motivo de consulta.
- El historial separa las anuladas; «Editar» tiene un solo botón «Anular».
- Enlaces entre historial, edición, calendario y detalle de la solicitud.

## Lo que falta (depende del acuerdo del grupo)

La reserva de horas por parte del solicitante (CU54) requiere modificar el formulario de solicitudes, que no es parte de mi módulo. Se acordará entre las cuatro integrantes antes de modificarlo, para no trabajar sobre los mismos archivos al mismo tiempo. Lo acordado hasta ahora:

1. Mantener la conexión existente mediante `solicitud_origen`.
2. El solicitante elige una hora libre, que sale de la disponibilidad configurada por cada profesional.
3. Evitar reservas duplicadas: un profesional no puede tener dos citas activas a la misma fecha y hora.
4. Si el coordinador rechaza la solicitud, la hora vuelve a quedar disponible.

Mi parte pendiente: el modelo de cita, el cálculo de horas libres y sus pruebas, sin tocar el formulario de solicitudes ni las vistas del coordinador.

## Notas

- Las capturas usan datos ficticios de prueba: no hay datos personales reales ni contraseñas.
- La regla «la fecha y hora de atención deben ser futuras» fue agregada por otra integrante; el registro rápido la respeta. Queda conversar con el grupo si corresponde, porque el RF15 habla de atenciones *realizadas*.
