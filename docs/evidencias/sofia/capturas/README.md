# Índice de capturas — Sofía Parra

- [30 de noviembre y 1 de diciembre: 9 capturas](30_noviembre_01_diciembre/README.md)
- [1 al 3 de diciembre: 97 capturas](01_al_03_diciembre/README.md)
- [4 de diciembre: 113 capturas](04_diciembre/README.md)

- [14 de diciembre: 5 capturas](14_diciembre/README.md)

**Total:** 224 capturas, con enlaces individuales en los índices.

## Comprobación técnica final del 4 de diciembre

Salida transcrita de la terminal compartida tras integrar el PR #100 (no es una ejecución nueva):

```text
git status
On branch main
Your branch is up to date with 'origin/main'.
nothing to commit, working tree clean

python manage.py check
System check identified no issues (0 silenced).

python manage.py makemigrations --check --dry-run --noinput
No changes detected

python manage.py migrate --plan
Planned operations:
  No planned migration operations.
```

- [PR #95](https://github.com/sofia201205/fundacion-sangre-verde/pull/95)
- [PR #97](https://github.com/sofia201205/fundacion-sangre-verde/pull/97)
- [PR #100](https://github.com/sofia201205/fundacion-sangre-verde/pull/100), integrado en `main` mediante `06a95a3`.

## Alcance

Los grupos documentales pueden contener antecedentes del mismo día; los resultados se interpretan según la fecha y etapa indicada. Pruebas realizadas en entorno local con cuentas y datos de prueba. Las pruebas de aportes y permutas corresponden a la integración de módulos del equipo, no a la autoría exclusiva de sus funcionalidades. El envío real de correo, el flujo de beneficiarios familiares, la integración del calendario y la validación de producción siguen pendientes. No se incluyen conversaciones privadas, archivos de usuarios, contraseñas ni archivos de configuración. Revisar las imágenes antes de publicar fuera del repositorio privado.

## 14 de diciembre de 2026 — Bloque de la tarde

- [Evidencias de revisión, integración, seguridad y configuración SMTP](14_diciembre_tarde/README.md).
- Aprobación e integración del PR #120.
- Validación independiente de 171 pruebas automatizadas.
- Integración del PR #123.
- Revisión técnica del PR #122.
- Respaldo preventivo y comprobación SHA256.
- Actualización de migraciones y validación de permisos PostgreSQL.
- Implementación y pruebas de configuración SMTP mediante el PR #124.
- Coordinación del equipo y validación de requerimientos con el cliente.

Se incorporan cinco capturas técnicas y transcripciones de los resultados obtenidos en terminal. El envío real de correos permanece pendiente de validación.

## 14 de diciembre de 2026 — Bloque nocturno

- [Evidencias de revisión técnica y pruebas de regresión](14_diciembre_noche/README.md).
- Investigación de la implementación de la HU02 (RF19).
- Validación independiente de 195 pruebas del PR #121.
- Validación de migraciones 0012 y 0015.
- Revisión técnica de los PR #118, #121 y #122.
- Aprobación e integración del PR #125.
- Ejecución de 171 pruebas de regresión del PR #124.

Se incorporan seis capturas técnicas y transcripciones de los resultados de terminal. Las 366 ejecuciones de pruebas fueron exitosas en versiones distintas del sistema.
## 15 de diciembre de 2026

- [Revisiones tecnicas, pruebas independientes y coordinacion](15_diciembre/README.md)
- Revision de los PR #121, #118 y #122.
- Validacion satisfactoria de 302 casos de prueba acumulados.
- Verificacion de 70 commits propios en 14 dias distintos.
- Integracion del PR #127.
- Validacion de regla de negocio de voluntariado con el cliente.
- Segunda revision independiente: 351 ejecuciones de pruebas aprobadas y cuatro problemas reproducidos mediante pruebas adicionales.
- Conservacion de siete pruebas propias como evidencia reproducible.
- Revision adicional de los PR #121, #118, #122 y #126.
