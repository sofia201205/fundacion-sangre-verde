# Actualización de casos de uso – Diciembre 2026

**Responsable:** Javiera
**Rama:** `feature/calendario-atenciones`
**Fecha:** 04/12/2026

Según la retroalimentación de la profesora, se debe simplificar el proceso para solicitar una atención y permitir que el solicitante elija una hora disponible. Para esto se agregó la disponibilidad de los profesionales y un calendario de atenciones. Se actualizaron solo los diagramas de los actores que cambian.

La numeración continúa la del informe: CU48 y CU49 (modificar y anular atención) y CU50 (aprobar o rechazar publicación) se agregaron en la revisión anterior.

## Resumen de cambios

| Actor | Caso de uso | Relación | Estado |
|---|---|---|---|
| Profesional | **CU51** Configurar disponibilidad | Asociado al actor | ✅ Implementado |
| Profesional | **CU52** Quitar horario de disponibilidad | «extend» de CU51 | ✅ Implementado |
| Profesional | **CU53** Consultar calendario de atenciones | Asociado al actor | ✅ Implementado |
| Solicitante registrado | **CU54** Seleccionar hora disponible | «include» de CU12 | ⏳ En desarrollo (depende de la integración con el formulario de solicitud) |
| Administrador general | **CU50** Aprobar o rechazar publicación | «extend» de CU41 | ✅ Implementado (revisión anterior) |

## Diagrama del Profesional

![Casos de uso del Profesional](cu_profesional.png)

## Diagrama del Solicitante registrado

![Casos de uso del Solicitante registrado](cu_solicitante_registrado.png)

## Diagrama del Administrador general

![Casos de uso del Administrador general](cu_administrador_general.png)

## Descripción de los casos de uso nuevos

### CU51 – Configurar disponibilidad
- **Actor:** Profesional.
- **Precondición:** el profesional inició sesión.
- **Flujo principal:**
  1. El profesional ingresa a «Mi disponibilidad».
  2. Marca uno o varios días de la semana.
  3. Indica la hora de inicio, la hora de término y la duración de cada atención (30, 45 o 60 minutos).
  4. Guarda el horario.
  5. El sistema crea el horario en cada día marcado y lo muestra en «Mi semana», con la cantidad de atenciones que caben.
- **Flujos alternativos:**
  - Si no marca ningún día, el sistema pide seleccionar al menos uno.
  - Si la hora de término no es posterior a la de inicio, el sistema muestra un error.
  - Si el horario es más corto que la duración de una atención, el sistema muestra un error.
  - Si el horario se cruza con otro ya registrado en alguno de los días, el sistema indica en qué días y no guarda ninguno.
- **Postcondición:** las horas configuradas quedan disponibles para que los solicitantes puedan reservarlas (CU54).

### CU52 – Quitar horario de disponibilidad
- **Actor:** Profesional.
- **Relación:** extiende CU51.
- **Flujo principal:** el profesional selecciona «Quitar» en un horario y confirma. El horario queda inactivo (no se borra) y deja de mostrarse en su semana y en el calendario.
- **Restricción:** un profesional solo puede quitar sus propios horarios.

### CU53 – Consultar calendario de atenciones
- **Actor:** Profesional.
- **Flujo principal:**
  1. El profesional ve el calendario del mes en «Mi disponibilidad».
  2. Los días en que atiende aparecen en negrita, los días sin horario en gris y los días con atenciones tienen un punto.
  3. Puede avanzar o retroceder de mes.
  4. Al seleccionar un día, ve sus atenciones de ese día y sus horas de atención, con las horas ocupadas marcadas.
- **Restricción:** el profesional solo ve sus propias atenciones.

### CU54 – Seleccionar hora disponible
- **Actor:** Solicitante registrado.
- **Relación:** incluido en CU12 «Enviar solicitud de atención».
- **Flujo principal propuesto:**
  1. Al enviar una solicitud de atención, el solicitante elige el área.
  2. El sistema muestra un calendario con los días y horas libres de los profesionales de esa área, según su disponibilidad (CU51) y descontando las horas ya reservadas.
  3. El solicitante elige una hora y continúa con su solicitud.
  4. La hora queda reservada y no puede ser elegida por otra persona.
- **Estado:** en desarrollo. El flujo final (quién confirma la cita y cómo se asigna el profesional) se acordará con el equipo del coordinador y del formulario de solicitudes.
