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

## 6. Revisión funcional completa de la plataforma (tarde)

Recorrido por todos los roles (visitante, solicitante, profesional, coordinador y administrador), en escritorio y en vista móvil, en un entorno aislado con datos ficticios. Hallazgos registrados como issues y asignados a sus responsables:

- Issue #136 (Mariana): el formulario de inscripción al aporte mensual aparece en el menú del administrador y no en la página pública; los datos bancarios siguen como provisionales.
- Issue #137 (Paula y Stefania): falta indicar qué fotografías y documentos adjuntar en la solicitud de atención.
- Issue #138 (Belén): confirmar con la Fundación si el registro debe pedir un documento de acreditación. El cliente respondió que se debe pedir la TICAR y la cédula de identidad; queda pendiente acordar el plazo de implementación.

Se verificó que la edición de usuarios por el administrador sincroniza la contraseña de la cuenta de inicio de sesión y del perfil (funcionamiento esperado).

## 7. Páginas de error en español (PR #139 — propio, código)

- La dirección inexistente mostraba la página técnica por defecto, en inglés.
- Se agregaron `templates/404.html`, con el diseño del sitio, y `templates/500.html`, independiente de la plantilla base (commit `455b650`).
- 2 pruebas nuevas; 13 pruebas de `applications.core`: **OK**. Verificación visual de la página 404.
- Revisora solicitada: Stefania.

## 8. Corrección de seguridad en información institucional y publicaciones (PR #140 — propio, código)

- Barrido de todas las vistas del proyecto para detectar vistas sin control de acceso.
- Se encontraron 6 vistas en `applications/core/views.py` sin sesión ni permisos: `editar_informacion_institucional`, `gestionar_publicaciones`, `crear_publicacion`, `editar_publicacion`, `archivar_publicacion` y `eliminar_publicacion`. Cualquier visitante podía modificar la información institucional o crear, editar y eliminar publicaciones.
- Se agregó `@staff_member_required` a las 6 (commits `8d83861` y `64eb655`).
- 9 pruebas nuevas de permisos; 22 pruebas de `applications.core`: **OK**.
- Las vistas de solicitudes, usuarios, permutas y voluntariado se revisaron y ya estaban protegidas.
- Revisora solicitada: Mariana.

## 9. Integración del PR #134

- Tras la aprobación de Javiera y la corrección de sus observaciones (commit `54d93c1`), se integró a `main` (merge `630ebff`).

## 10. Revisión de la limpieza de respaldos en la rama de Mariana (PR #118)

- Mariana informó que eliminó los respaldos y las imágenes de prueba de su rama. La rama fue reescrita (`079f4bf` → `078b142`).
- Se verificó que la diferencia entre ambos commits solo elimina archivos de `backups/` y archivos de prueba de `credenciales_privadas`, y agrega `backups/` a `.gitignore`. Ningún commit de la rama contiene la carpeta `backups/`.
- Se detectó que, al reescribir el historial, la rama quedó sin base común con `main` (`no merge base`). Integrarla tal como está eliminaría de `main` evidencias de Paula, el manual de uso y las migraciones 0012 a 0017 de solicitudes.
- Se comprobó que el commit `064edbd` de su rama es idéntico a `main` en el merge del PR #127 (`550717b`), lo que permitió aislar su trabajo real: 22 archivos. Se revisaron los archivos fuera de su módulo (`core/views.py`, `config/settings/base.py`, `docker-compose.yml`): los cambios son intencionales. Tres archivos que solo eliminaban líneas en blanco se excluyeron.
- Se enviaron a Mariana los pasos para trasladar su trabajo a una rama nueva basada en `main`, con sus propios commits, ejecutar las pruebas y cerrar el PR #118 con la explicación.

## 11. Documentos de acreditación en el registro público (PR #141 — propio, código)

- Según la respuesta del cliente registrada en el issue #138, al crear una cuenta se debe adjuntar la TICAR y la cédula de identidad, y el administrador debe revisarlas antes de habilitar la cuenta.
- Campos `documento_ticar` y `documento_cedula` en el perfil `Usuario`, almacenados en `documentos_privados/registro/` (no públicos). La migración 0007 solo agrega campos opcionales en la base de datos, por lo que no afecta a las cuentas existentes.
- Ambos documentos son obligatorios en el formulario de registro. Se aceptan PDF, JPG o PNG de hasta 5 MB y se valida que el contenido corresponda al formato.
- Enlaces «Ver TICAR» y «Ver cédula» en la lista de usuarios. La descarga solo está permitida al administrador general (sin sesión se redirige; otros usuarios reciben 403).
- 6 pruebas nuevas: **OK**. Suite completa: 264 pruebas **OK**. `makemigrations --check`: sin cambios pendientes (commit `c9b3164`).
- Revisora solicitada: Paula.

## 12. Apoyo a Stefania con su entorno local

- Su entorno no tenía aplicadas las migraciones 0012 a 0014 de solicitudes (ya integradas en `main`), por lo que fallaban «Mi disponibilidad», «Solicitudes asignadas» e «Historial de atenciones».
- Se le indicó actualizar `main`, revisar el plan de migraciones y respaldar su base local antes de migrar (respaldo verificado, no vacío). Las migraciones se aplicaron correctamente y las tres secciones volvieron a funcionar.

## 13. Coordinación con el cliente (a través de la PO)

- Se preparó un único mensaje con las consultas pendientes, que la PO envió a la Fundación.
- Respuestas: la TICAR y la cédula sirven para activos, en retiro y familiares (valida el PR #141); al solicitar atención también se deben adjuntar la TICAR y el carnet de identidad (informado a Paula para el issue #137); la visión se solicitará a la secretaria de la Fundación (gestión de la PO); el manual y las instrucciones de respaldo se enviarán al correo del cliente.