# Casos de uso actualizados – Entrega final

**Responsable:** Javiera
**Rama:** `fix/calendario-atenciones-final`
**Fecha:** 13/12/2026

En esta entrega se completó el flujo de atención entre el solicitante y el profesional:

1. El solicitante envía su solicitud (CU12).
2. El coordinador del área la revisa y asigna un profesional.
3. El solicitante reserva su hora entre las horas libres de ese profesional (CU54).
4. Después de la fecha, el profesional confirma si la atención se realizó (CU55) o no (CU56).

La numeración continúa la del informe.

## Resumen de cambios

| Actor | Caso de uso | Relación | Cambio |
|---|---|---|---|
| Profesional | **CU20** Registrar atención (caso excepcional) | «extend» de CU18 | Modificado: el profesional solo agenda cuando la persona no puede reservar por su cuenta |
| Profesional | **CU21** Consultar historial de atenciones | Asociado al actor | Modificado: muestra solo atenciones realizadas |
| Profesional | **CU55** Confirmar atención realizada | «extend» de CU18 | Nuevo |
| Profesional | **CU56** Registrar atención no realizada | «extend» de CU18 | Nuevo |
| Solicitante registrado | **CU54** Reservar hora de atención | Asociado al actor | Modificado: antes era «include» de CU12; ahora ocurre después de la asignación del profesional |
| Solicitante registrado | **CU57** Cambiar hora reservada | «extend» de CU54 | Nuevo |
| Profesional | **CU48** Modificar atención registrada | «extend» de CU18 y de CU21 | Modificado: antes solo extendía CU21; ahora también se usa desde el detalle de la solicitud |
| Profesional | **CU49** Anular atención registrada | «extend» de CU48 | Modificado: antes extendía CU21; la anulación se hace desde la página de modificación |

Sin cambios: CU18, CU19, CU51, CU52 y CU53 (solo se actualizaron sus descripciones).

## Diagrama del Profesional

![Casos de uso del Profesional](cu_profesional.png)

## Diagrama del Solicitante registrado

![Casos de uso del Solicitante registrado](cu_solicitante_registrado.png)

## Diagrama del Administrador general

![Casos de uso del Administrador general](cu_administrador_general.png)

## Estados de una atención

Todas las páginas del profesional usan los mismos nombres:

| Estado | Significado |
|---|---|
| Esperando reserva | La solicitud tiene profesional asignado, pero todavía no tiene hora |
| Agendada | Tiene hora y la fecha todavía no llega |
| Por confirmar | La fecha ya pasó y el profesional no ha indicado si se realizó |
| Realizada | El profesional confirmó la atención; aparece en el historial |
| No realizada | La fecha pasó y el profesional registró que no se realizó (CU56); la solicitud vuelve a *Esperando reserva* |
| Anulada | El profesional la anuló (CU49); la solicitud vuelve a *Esperando reserva* |

Las atenciones *No realizada* y *Anulada* aparecen aparte en el historial, cada una con su estado.

## Reglas que aplican a todos los casos

- Solo se ofrecen horas **dentro de los horarios** configurados por el profesional (CU51) y **que no se crucen** con otra atención, considerando la duración de cada cita.
- No se ofrecen horas que ya pasaron.
- La reserva muestra las horas libres de las **próximas dos semanas**.
- Cada profesional solo ve sus propias solicitudes y atenciones. Un profesional que intenta abrir una solicitud de otro recibe "página no encontrada".
- Dos personas no pueden reservar la misma hora, aunque lo hagan al mismo tiempo.

## Descripción de los casos de uso

### CU18 – Consultar solicitudes asignadas
- **Actor:** Profesional.
- **Flujo principal:** el profesional ve sus solicitudes agrupadas por urgencia: *Por confirmar*, *Agendadas* (la más próxima primero, con "Hoy" y "Mañana") y *Esperando reserva* (plegado, la que lleva más tiempo esperando primero). Las atenciones realizadas salen de esta lista y pasan al historial (CU21).

### CU20 – Registrar atención (caso excepcional)
- **Actor:** Profesional.
- **Relación:** extiende CU18.
- **Precondición:** la solicitud está asignada al profesional y no tiene hora.
- **Flujo principal:**
  1. En el detalle de la solicitud, el profesional abre "¿No puede reservar por su cuenta? Agéndala tú".
  2. Elige un día y una de sus horas libres, y el tipo de atención.
  3. El sistema agenda la atención.
- **Flujo alternativo:** si el profesional no tiene horarios configurados, el sistema le indica que los configure en "Mi disponibilidad".

### CU21 – Consultar historial de atenciones
- **Actor:** Profesional.
- **Flujo principal:** el profesional ve sus atenciones realizadas con número de solicitud, fecha, persona atendida y tipo de atención. Puede filtrar por mes. Si tiene atenciones por confirmar, ve un aviso con un enlace para revisarlas.
- **Flujo alternativo:** las atenciones anuladas o no realizadas se muestran aparte, en una lista plegada.

### CU48 – Modificar atención registrada
- **Actor:** Profesional.
- **Relación:** extiende CU18 y CU21.
- **Flujo principal:**
  - Desde el **detalle de la solicitud** (CU18), en una atención **agendada o por confirmar**, "Cambiar fecha u hora" permite elegir otra hora libre.
  - Desde el **historial** (CU21), en una atención **realizada**, "Editar" permite corregir la fecha, la hora o el tipo; la fecha debe ser pasada.

### CU49 – Anular atención registrada
- **Actor:** Profesional.
- **Relación:** extiende CU48.
- **Flujo principal:** en la página de modificación de la atención (CU48), el profesional presiona "Anular atención" y confirma. Queda en el historial como *Anulada* y la solicitud vuelve a *Esperando reserva*.

### CU51 – Configurar disponibilidad
- **Actor:** Profesional.
- **Flujo principal:**
  1. En "Mi disponibilidad", el profesional marca uno o varios días.
  2. Indica hora de inicio, hora de término y duración de cada cita.
  3. Guarda el horario, que se repite todas las semanas.
- **Flujos alternativos:** el sistema rechaza el horario si no se marca ningún día, si el término no es posterior al inicio, si es más corto que una cita o si se cruza con otro horario.
- **Postcondición:** las horas quedan disponibles para la reserva (CU54) y para el caso excepcional (CU20).

### CU52 – Quitar horario de disponibilidad
- **Actor:** Profesional.
- **Relación:** extiende CU51.
- **Flujo principal:** el profesional quita un horario y confirma. Deja de ofrecerse para reservas nuevas; las citas ya reservadas se mantienen.

### CU53 – Consultar calendario de atenciones
- **Actor:** Profesional.
- **Flujo principal:** en "Mi agenda", el profesional ve el calendario del mes. Los días que atiende aparecen en negrita y los días con citas tienen un punto. Al elegir un día ve sus citas y sus horas libres (las seguidas se agrupan); también puede ver la semana completa. Al entrar sin elegir día, se abre el próximo día que atiende.

### CU54 – Reservar hora de atención
- **Actor:** Solicitante registrado.
- **Precondición:** el coordinador asignó un profesional a la solicitud.
- **Flujo principal:**
  1. En "Mis solicitudes", el solicitante presiona "Reservar hora".
  2. El sistema muestra al profesional asignado y los días de las próximas dos semanas que tienen horas libres.
  3. El solicitante elige un día y una hora, y confirma.
  4. La atención queda agendada y aparece en la agenda del profesional.
- **Flujos alternativos:**
  - Si la solicitud aún no tiene profesional, el sistema indica que podrá reservar cuando se le asigne uno.
  - Si otra persona tomó la hora mientras tanto, el sistema avisa que ya no está disponible y pide elegir otra.
  - Si no hay horas libres en las próximas dos semanas, el sistema lo indica.

### CU55 – Confirmar atención realizada
- **Actor:** Profesional.
- **Relación:** extiende CU18.
- **Precondición:** la fecha y hora de la atención ya pasaron.
- **Flujo principal:** el profesional presiona "Se realizó" en la lista o "Sí, se realizó" en el detalle, y confirma el aviso. La atención queda realizada y pasa al historial (CU21).
- **Restricción:** no se puede confirmar antes de la fecha de la atención.

### CU56 – Registrar atención no realizada
- **Actor:** Profesional.
- **Relación:** extiende CU18.
- **Precondición:** la fecha y hora de la atención ya pasaron y no está confirmada.
- **Flujo principal:** el profesional presiona "No se realizó" en el detalle y confirma. La atención queda registrada como no realizada y la solicitud vuelve a *Esperando reserva*, para que la persona pueda reservar una nueva hora (CU54).

### CU57 – Cambiar hora reservada
- **Actor:** Solicitante registrado.
- **Relación:** extiende CU54.
- **Precondición:** la atención está agendada y su fecha todavía no llega.
- **Flujo principal:** el solicitante presiona "Cambiar hora", elige otra hora libre y confirma. La misma atención se actualiza con la nueva fecha.
- **Restricción:** el solicitante no puede cambiar una atención cuya fecha ya pasó, ya sea que esté *Por confirmar* (el profesional todavía no indica si se realizó) o *Realizada*. En ese caso el sistema le muestra que el profesional está confirmando la atención.
