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
