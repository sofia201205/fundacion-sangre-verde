# Evidencias individuales de Sofia - 15 de diciembre de 2026

## 1. Revision independiente del PR #121 - Solicitudes

Commit revisado: 4b38483.

- Entorno aislado mediante Docker y PostgreSQL.
- Migraciones desde cero exitosas.
- 201 pruebas automatizadas aprobadas en 153,567 segundos.
- Tres pruebas propias de privacidad del comprobante aprobadas.
- Acceso del propietario: HTTP 200.
- Acceso de otro titular: HTTP 404.
- Acceso sin sesion: HTTP 302.
- Duplicidad de beneficiarios titulares confirmada con datos ficticios.
- Solicitud formal de correcciones registrada.

![Revision PR121](04_revision_PR121.png)

## 2. Contribucion individual - A2

- 70 commits propios, excluyendo fusiones.
- 14 dias distintos de contribucion.
- Periodo: 15 de octubre al 14 de diciembre.
- Conteo realizado mediante Git, utilizando el correo de autoria configurado y las ramas disponibles localmente.

## 3. Revision independiente del PR #118 - Aportes y permutas

Commit revisado: 3d28bce.

- Migraciones desde cero exitosas.
- 96 pruebas originales aprobadas en 73,769 segundos.
- Deteccion de dos pruebas incorrectamente indentadas.
- Correccion temporal de indentacion en copia aislada.
- Prueba de error SMTP aprobada.
- Prueba de Django Admin inicialmente fallida con HTTP 403.
- Correccion del permiso change_solicitudpermuta en la prueba.
- Reejecucion exitosa sin modificar el codigo funcional.
- Observaciones adicionales de seguridad, concurrencia y privacidad comunicadas.

![Revision PR118](09_revision_PR118.png)

## 4. Revision del PR #122 - Respaldo A8

Commit revisado: ad07e57.

- Revision de scripts PowerShell y Bash.
- Revision de politica de respaldo y recuperacion.
- Identificacion de riesgos de perdida de documentos.
- Solicitud de validacion de integridad y aislamiento completo.
- Los scripts corregidos no fueron ejecutados durante esta revision.

![Revision PR122](10_revision_PR122.png)

## 5. Integracion y coordinacion

- PR #127 aprobado por Belen e integrado en main.
- Main actualizado al commit 550717b.
- PR #124 de SMTP pendiente de revision independiente.
- Regla de postulaciones activas duplicadas validada por el cliente y comunicada a Krishna.
- Entornos aislados de Paula y Mariana detenidos.

![Integracion PR127](11_integracion_PR127.png)

## 6. Balance y limitaciones

Se comprobaron satisfactoriamente 302 casos de prueba acumulados en distintas ejecuciones, incluyendo dos pruebas recuperadas mediante ajustes locales. No corresponden a 302 pruebas unicas.

Se conservan cuatro capturas de las revisiones e integracion. Los resultados de terminal se documentan textualmente.

No se modifico la base de datos original durante las pruebas independientes. Los PR #118, #121 y #122 permanecen pendientes de correcciones.

Criterios relacionados: A1, A2, A3, A4, A5, A6, A7 y A8.

---

## 7. Segunda revision independiente - jornada de tarde

### PR #121 - Solicitudes y beneficiarios

Commit revisado: c9df103.

- Actualizacion del entorno aislado de Docker.
- Migracion 0017 aplicada correctamente.
- 250 pruebas aprobadas en 171,026 segundos.
- Incluye 247 pruebas de la autora y tres pruebas propias de privacidad.
- Verificacion de 30 pruebas de gestion de areas, incluidas en las 250 anteriores.
- Simulacion exitosa de configuracion de las cuatro areas oficiales.

Se incorporo una prueba propia adicional de integracion:
tests_rut_integracion_independiente.py.

Resultado: fallo confirmado al crear dos beneficiarios para el mismo titular cuando el RUT tiene formatos distintos.

Se solicito normalizar el RUT en los dos flujos de creacion y asignacion, conservando los registros historicos.

Estado: pendiente de correccion y nueva validacion.

### PR #118 - Aportes y permutas

Commit revisado: 9bb7c25.

- Actualizacion de una copia aislada limpia.
- Conservacion de las modificaciones temporales anteriores mediante Git stash.
- 101 pruebas originales aprobadas en 79,832 segundos.
- Simulacion de fallo SMTP ejecutada correctamente.

Se incorporaron tres pruebas propias adicionales en:
tests_revision_independiente.py.

Resultados:

- Error al rechazar una permuta desde Django Admin por una funcion duplicada.
- Fallo al impedir la carga de un archivo TXT desde Django Admin.
- Fallo al verificar la correspondencia entre extension y contenido del archivo.

Tambien se identificaron riesgos en la migracion de credenciales privadas y en la recuperacion de recordatorios pendientes.

Estado: pendiente de correcciones.

### PR #122 - Respaldo y recuperacion A8

Commit revisado: 1c7ba86.

- Revision de los cuatro scripts PowerShell y Bash.
- Verificacion de la incorporacion de SHA-256 y extraccion temporal.
- Deteccion de regresiones en confirmacion, detencion del servicio web y restauracion transaccional.
- Deteccion de riesgos al eliminar bases alternativas y reemplazar documentos.

Los scripts de restauracion no fueron ejecutados durante esta revision debido a los riesgos identificados.

Estado: pendiente de correcciones y prueba integral aislada.

### PR #126 - Coordinacion y trazabilidad

Commit revisado: 05a94c1.

- Revision de las tres actas de reuniones.
- Revision de la trazabilidad y evidencias de pruebas.
- Solicitud de ajustes en identificadores RF, enlaces, reglas de negocio y privacidad de las comunicaciones.
- Solicitud de actualizar la prueba RF16 con datos ficticios.

Estado: pendiente de ajustes documentales.

## 8. Balance de la jornada de tarde

- 351 ejecuciones de pruebas aprobadas.
- Cuatro pruebas propias adicionales: tres fallos de asercion y un error.
- Cuatro PR revisados.
- Observaciones comunicadas a las responsables.
- Entornos de revision aislados detenidos.
- Base de datos original sin modificaciones.
- PR propios #124 y #128 pendientes de revision externa.

Los resultados corresponden a distintas ejecuciones y no representan 351 pruebas unicas. Las revisiones no implican aprobacion definitiva de los PR pendientes.

## 9. Archivos de pruebas independientes

Se conservan los archivos elaborados durante las revisiones tecnicas:

- [Privacidad del comprobante - 3 pruebas](pruebas_independientes/tests_privacidad_comprobante.py)
- [Normalizacion del RUT titular - 1 prueba](pruebas_independientes/tests_rut_integracion_independiente.py)
- [Permutas y validacion documental - 3 pruebas](pruebas_independientes/tests_revision_independiente.py)

Estos archivos se incluyen como evidencia individual y no modifican las aplicaciones del sistema.

Para reproducir las pruebas, deben copiarse al directorio de la aplicacion correspondiente dentro de una copia aislada del commit revisado: applications/solicitudes para el PR #121 y applications/permutas para el PR #118.

Las pruebas utilizan datos ficticios y no requieren intervenir la base de datos original.

## 10. Revision final e integracion del PR #121

Fecha: 15/12/2026.

Commit corregido: 13113df.

- Revision de la normalizacion del RUT en los flujos de creacion y asignacion de solicitudes.
- Reutilizacion de beneficiarios existentes sin modificar registros historicos.
- Seis pruebas especificas de integracion aprobadas en 5,242 segundos.
- 256 pruebas generales aprobadas en 176,713 segundos.
- Se verifico la correccion del defecto reproducido durante la revision independiente anterior.
- Aprobacion formal del PR #121 mediante GitHub.
- Integracion en main mediante el commit 64d1814.

### Regresion posterior a la integracion

- Construccion exitosa de Docker en entorno aislado.
- 256/256 pruebas aprobadas en 175,019 segundos.
- Cero fallos y errores.
- Django system check sin problemas.
- Entorno aislado detenido al finalizar.
- Base de datos original sin modificaciones.

Las pruebas generales incluyen las 252 pruebas de la rama revisada y cuatro pruebas independientes propias. Las ejecuciones sucesivas no representan pruebas unicas adicionales.

Permanece pendiente la verificacion preventiva de los registros existentes antes de migrar la base original y la recepcion efectiva de correos mediante SMTP institucional.

Estado: PR aprobado, integrado y validado mediante pruebas de regresion.

## 11. Correcciones e integracion del PR #124 - Correo SMTP

Fecha: 15/12/2026.

- Atencion de las tres observaciones de la revision independiente de Javiera.
- Seleccion automatica del puerto 587 con STARTTLS y 465 con SSL.
- Validacion de puertos personalizados y rechazo de valores invalidos.
- Seis comprobaciones especificas de configuracion SMTP aprobadas.
- Incorporacion de tres pruebas automatizadas de recuperacion de contrasena.
- Verificacion de sincronizacion de contrasenas, enlace de un solo uso y cuentas inactivas o desconocidas.
- Tres pruebas especificas aprobadas en 3,175 segundos.
- Regresion general: 255/255 pruebas aprobadas en 177,284 segundos.
- Actualizacion de la documentacion de configuracion de correo.

Commits propios: a7857de y db233af.

Nueva revision independiente aprobada por Javiera.

Integracion en main: 827ec71.

La entrega efectiva de correos institucionales permanece pendiente de las credenciales autorizadas. No se realizaron envios reales.

## 12. Revision documental del PR #129

- Revision del commit 1785931 de Javiera.
- Verificacion de la reorganizacion del manual por paginas y preguntas frecuentes.
- Verificacion de la trazabilidad de las 171 pruebas registradas en el commit e106152.
- Distincion entre configuracion SMTP y entrega efectiva de correos.
- Revision de evidencias individuales y coordinacion de EP03.
- Aprobacion formal e integracion del PR.

Commit de integracion: 5a020ae.

## 13. Revisiones pendientes y coordinacion tecnica

### PR #118 - Aportes y permutas

- Revision de los cambios del commit 079f4bf.
- Identificacion de archivos de respaldo incorporados al control de versiones.
- Revision del riesgo de exposicion de informacion y necesidad de excluir los respaldos del repositorio.
- Permanecen pendientes las correcciones y nuevas pruebas independientes.

Estado: pendiente de aprobacion.

### PR #122 - Respaldo y restauracion

- Revision de los cuatro scripts PowerShell y Bash del commit 7b7c600.
- Verificacion de las mejoras de confirmacion, integridad SHA-256, respaldo preventivo y aislamiento.
- Deteccion de riesgos pendientes en la recuperacion ante fallos, reinicio del servicio web y restauracion parcial de documentos.
- Preparacion de observaciones y casos de prueba aislados.

Estado: pendiente de correcciones. No se ejecutaron restauraciones sobre la base original.

### Coordinacion del equipo

- Apoyo a Belen en el diagnostico de errores 404, CSRF y NoReverseMatch de la HU02.
- Orientacion para cargar datos reales del perfil y utilizar el formulario de edicion.
- Verificacion visual del acceso al perfil y al formulario de edicion.
- Orientacion para integrar los cambios mediante PR, sin modificar directamente main.
- Seguimiento de la validacion de postulaciones duplicadas de voluntariado y del conflicto de migraciones informado por Krishna.
- Seguimiento del cierre de las tareas de Paula y de la EP03 compartida con Javiera.

## 14. Regresion integrada nocturna

Commit evaluado: 827ec71.

- Integracion de los PR #121, #124 y #129.
- Construccion exitosa de Docker.
- PostgreSQL en entorno aislado.
- 259/259 pruebas aprobadas en 179,593 segundos.
- Cero fallos y errores.
- Django system check sin problemas.
- Base de datos de pruebas eliminada al finalizar.
- Contenedores detenidos.
- Base de datos original sin modificaciones.

La ejecucion incluye 255 pruebas incorporadas al proyecto y cuatro pruebas independientes propias. Los resultados de ejecuciones anteriores no se contabilizan como pruebas unicas adicionales.

Estado: regresion integrada exitosa.

## 15. Revision independiente y cierre de EP03

Fecha: 15/12/2026.
Issue: #7.
Commit evaluado: 827ec71.

- Revision de los seis criterios originales de la epica.
- Verificacion de las contribuciones individuales de Paula y Javiera.
- Elaboracion de cuatro pruebas independientes de interfaz inicial, archivos estaticos y acceso administrativo.
- Resultado: 4/4 pruebas aprobadas en 0,417 segundos.
- Revision visual de pagina inicial, identidad institucional, navegacion y pie de pagina.
- Comprobacion visual del formulario de autenticacion administrativa.
- Entorno aislado de Docker utilizado mediante el puerto 8001.
- Cierre formal del issue con comentario de validacion.
- Estado del proyecto actualizado a Done.
- Contenedores detenidos al finalizar.

Archivo de pruebas: [Revision independiente EP03](pruebas_independientes/tests_ep03_revision.py).

Las cuatro pruebas se ejecutaron por separado de la regresion anterior de 259 pruebas. No se modifico la base de datos original.

Estado: EP03 finalizada.

## 16. Revision nocturna de voluntariado y HU02

Fecha: 15/12/2026.

### Voluntariado - Krishna

Commit revisado: c799c16.

- Revision de 22 pruebas automatizadas incorporadas a su rama.
- Identificacion de duplicidad en la migracion de Profesional.
- Identificacion de riesgos de duplicidad por formatos historicos de RUT y correo.
- Elaboracion de tres pruebas independientes de autorizacion.
- Ejecucion sobre main, commit 827ec71.
- Resultado: 3/3 pruebas aprobadas en 1,921 segundos.
- Confirmacion de proteccion existente mediante la funcion _exigir_admin_voluntariado.
- Necesidad de conservar dicha proteccion al integrar la rama de voluntariado.

Archivo: [Pruebas independientes de permisos](pruebas_independientes/tests_permisos_revision_independiente.py).

Estado: pendiente de correcciones de migraciones, normalizacion historica y validacion de la rama integrada.

### PR #131 - HU02 de Belen

Commit revisado: 357ae64.

- Revision estatica de formularios, vistas, rutas y plantillas.
- Verificacion de la lista de campos editables y proteccion CSRF.
- Identificacion de ajustes pendientes de permisos, validaciones, navegacion y coherencia visual.
- Solicitud de pruebas automatizadas de edicion y sincronizacion de correo.

Estado: pendiente de correcciones y validacion independiente.

No se modifico la base de datos original.

## 17. Comprobacion preventiva de datos existentes

Fecha: 15/12/2026.
Version de referencia: 827ec71.

Se verifico la base de datos original mediante transacciones PostgreSQL de solo lectura, con el servicio web detenido.

### Solicitudes

| Tipo | Registros | Formatos inconsistentes | Duplicados |
|---|---:|---:|---:|
| Funcionario titular | 0 | 0 | 0 |
| Usuario | 1 | 0 | 0 |

No se detectaron incompatibilidades en los registros evaluados respecto de los criterios de las migraciones 0016 y 0017.

### Voluntariado

- Postulaciones activas: 0.
- RUT inconsistentes: 0.
- Correos inconsistentes: 0.
- Duplicados por RUT: 0.
- Duplicados por correo: 0.

### Medidas de proteccion

- Consultas ejecutadas mediante BEGIN TRANSACTION READ ONLY.
- Confirmacion de modo solo lectura.
- Resultados exclusivamente agregados, sin datos personales.
- Transacciones finalizadas con ROLLBACK.
- Contenedor original detenido al finalizar.
- Sin aplicacion de migraciones ni modificaciones de registros.

Permanece pendiente generar y verificar el respaldo preventivo antes de migrar la base original. Los controles deberan repetirse inmediatamente antes de la migracion.

## 18. Revision independiente complementaria EP02 y revalidacion final

Fecha: 15/12/2026.
Commit evaluado: 827ec71.
Entorno aislado: fsv-revision-121-1512.

| Comprobacion | Resultado |
|---|---|
| EP02: creacion y visualizacion desde Django Admin | 1/1 aprobada |
| EP03: interfaz inicial y acceso administrativo | 4/4 aprobadas |
| Privacidad de comprobantes | 3/3 aprobadas |
| Reutilizacion de titular con distinto formato de RUT | 1/1 aprobada |
| Permisos de voluntariado | 3/3 aprobadas |
| Total de esta revalidacion | 12/12 aprobadas |

- EP02: 0,840 segundos.
- EP03: 0,406 segundos.
- Privacidad, RUT y voluntariado: 4,083 segundos.
- Cero fallos y errores.
- Django system check sin problemas.
- Migraciones de la base de prueba ejecutadas correctamente.
- Base temporal test_fsv_revision_121 eliminada al finalizar cada ejecucion.
- Entorno Docker aislado detenido al finalizar.
- Sin intervencion sobre la base de datos original.

Archivo nuevo: [Prueba independiente EP02](pruebas_independientes/tests_ep02_revision.py).

La prueba EP02 verifica la creacion y visualizacion de una solicitud
desde Django Admin con datos ficticios y sus relaciones correspondientes.
La aprobacion se limita al criterio efectivamente comprobado.

Las restantes pruebas corresponden a una revalidacion de casos previos.
No se contabilizan como pruebas unicas adicionales a la regresion anterior.

## 19. Cierre de EP02 y revisiones formales complementarias

- Issue #6 (EP02): cerrado como completado tras verificar sus seis criterios originales. Estado del tablero: Done.
- PR #126: solicitud formal de cambios sobre el commit 05a94c1.
- PR #130: solicitud formal de cambios sobre el commit c799c16.
- PR #131: solicitud formal de cambios sobre el commit 357ae64.
- PR #128: evidencias actualizadas, sin conflictos y pendientes de revision externa.

Los PR con observaciones permanecen abiertos hasta que sus responsables incorporen y demuestren las correcciones.
