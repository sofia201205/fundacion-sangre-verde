# Evidencias individuales — 16 de diciembre de 2026

**Integrante:** Sofía Parra (Scrum Master)

Todas las verificaciones se realizaron en entornos aislados de Docker con datos ficticios. No se usó la base de datos original ni datos reales.

## 1. Revisión técnica del PR #132 (inicio para visitantes — Javiera y Stefania)

- Revisión de `baf4054` combinado localmente con main (`827ec71`), sin publicar la combinación.
- Pruebas: 6 del inicio, 4 independientes de EP03 y 1 adicional de inicio de sesión real del solicitante: **11/11 aprobadas**.
- Revisión visual en escritorio y en vista móvil de 440 px.
- Portada, logo e imagen principal respondieron 200 con el arranque normal de Docker.
- Hallazgo de privacidad: el coordinador del área puede ver el motivo de la solicitud, por lo que la frase «Solo el profesional asignado conoce el motivo de tu consulta» no describe el acceso real. Se sugirió una redacción alternativa. Pendiente del commit de corrección.
- Revisión registrada como comentario en el PR (sin aprobar ni solicitar cambios).

## 2. Manual de administración y coordinación (PR #133 — propio)

- Commits `00833a2`, `b2a8b6d` y `ff475a2`.
- Se enlazaron los manuales desde el README y se agregó un manual complementario para el administrador general y el coordinador de área.
- Se incorporaron los nombres exactos de botones y menús y 8 capturas con datos ficticios.
- Validación visual de listado y registro de usuarios, listado y detalle de solicitudes, registrar revisión, restricciones de estado, actualizar estado y asignación de profesional. No se guardaron cambios.
- Revisora solicitada: Belén.

## 3. Corrección de texto en inglés en «Registrar revisión» (PR #134 — propio, código)

- Hallazgo durante la revisión del manual: el campo Resultado mostraba «- Select an option -».
- Causa: texto de la opción vacía que agrega Django y que no está traducido al español en la versión instalada.
- Corrección en `RevisionSolicitudForm` (commit `16c39cc`): la opción vacía muestra «Seleccione una opción» y se conservan los resultados válidos.
- Nueva prueba `tests_revision_formulario.py` con 3 casos (opción vacía en español y sin texto en inglés, conservación de los resultados válidos y resultado vacío rechazado).
- 243 pruebas de `applications.solicitudes` en entorno aislado: **OK**, sin fallos ni errores.
- Verificación visual posterior: el campo muestra «Seleccione una opción», «Aprobada» y «Rechazada». No se guardó la revisión.
- Revisora solicitada: Javiera.

## 4. Integración del PR #128 (evidencias del 15/12)

- Aprobado por Belén. Se verificó que solo modifica archivos dentro de `docs/` antes de integrarlo.
- Integrado a main con el commit `5bbeb1a`.

## 5. Coordinación del equipo

- Seguimiento del contenido institucional solicitado a la Fundación (gestión de la PO). Se propuso registrarlo en un issue y repartir su incorporación entre integrantes distintas de la PO.
- Orientación a la PO para documentar su contribución individual en EP02 (issue #6) con commits, PR o evidencias verificables.