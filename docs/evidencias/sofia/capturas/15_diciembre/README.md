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
