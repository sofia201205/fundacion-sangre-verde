# Evidencias individuales - 14 de diciembre de 2026

Responsable: Sofia Parra - Scrum Master.

## 1. Revisiones tecnicas

| PR | Actividad | Evidencia |
|---|---|---|
| #118 | Revision de aportes, permutas y seguridad | [Captura 01](01_revision_PR118.png) |
| #121 | Revision de solicitudes, pruebas y conflictos | [Captura 02](02_revision_PR121.png) |
| #120 | Validacion independiente del calendario y permisos | [Captura 04](04_validacion_PR120.png) |
| #122 | Validacion independiente de respaldo y restauracion | [Captura 05](05_validacion_A8_PR122.png) |

[Detencion del entorno Docker original](03_docker_original_detenido.png).

## 2. Validacion independiente del PR #120

Se integro temporalmente el commit 833b797 de Javiera con
main, commit 6790609, mediante un worktree independiente.

Entorno Docker: fsv-revision-120-1412.
Base de datos: fsv_revision_120.

La construccion de Docker y las migraciones desde cero
finalizaron correctamente.

### Resultados de terminal transcritos

Pruebas generales:

```text
Found 166 test(s).
System check identified no issues (0 silenced).
Ran 166 tests in 140.998s
OK
```

Prueba cruzada del coordinador:

```text
test_coordinador_normal_visualiza_cita_y_respeta_area ... ok
Ran 1 test in 2.066s
OK
```

Pruebas adicionales de seguridad:

```text
test_otro_profesional_no_puede_confirmar ... ok
test_otro_profesional_no_puede_marcar_no_realizada ... ok
Ran 2 tests in 2.580s
OK
```

Resultado acumulado: 169 pruebas exitosas en tres ejecuciones
independientes.

Se comprobo la asignacion automatica de permisos, el acceso
del coordinador a citas de su area y el bloqueo de accesos
no autorizados mediante respuestas HTTP 404.

Las tres pruebas adicionales fueron preparadas durante esta
revision y permanecen respaldadas localmente, pendientes de
incorporacion al repositorio.

## 3. Respaldo y restauracion - A8

Se utilizo un registro ficticio en PostgreSQL, sin datos
personales y sin intervenir la base de datos original.

| Etapa | Resultado |
|---|---|
| Creacion del registro | 1 registro |
| Respaldo pg_dump | 149 KB |
| Entradas del respaldo | 393 |
| Formato | CUSTOM |
| Eliminacion simulada | 0 registros |
| Restauracion pg_restore | Codigo de salida 0 |
| Recuperacion | 1 registro |

Salida de terminal transcrita:

```text
BASE DE DATOS: fsv_revision_120
CONTEO DESPUES DE RESTAURAR: 1
ID RECUPERADO: 1
NOMBRE RECUPERADO: A8 Prueba restauracion 1412
DESCRIPCION RECUPERADA: Registro ficticio para validar respaldo
RESULTADO: RESTAURACION EXITOSA
```

Se utilizaron comandos adaptados a PowerShell con las
opciones --exit-on-error y --single-transaction.

## 4. Contribuciones individuales

- A3: Revision tecnica de cuatro PR del equipo.
- A4: Creacion y ejecucion de tres pruebas cruzadas.
- A5: Validacion de integracion temporal con main.
- A7: Verificacion de permisos y restricciones de acceso.
- A8: Demostracion efectiva de respaldo y restauracion.
- A9: Construccion aislada de Docker y migraciones desde cero.

## 5. Pendientes y alcance

- Resolver conflictos del PR #121.
- Completar observaciones de los PR #118, #120 y #122.
- Validar los scripts originales de respaldo y restauracion.
- Incorporar respaldo y recuperacion de documentos privados.
- Actualizar el DER despues de integrar los modulos pendientes.
- Incorporar las pruebas cruzadas al repositorio.

Los PR revisados permanecen abiertos y sin fusionar.
Las salidas de terminal corresponden a transcripciones de
las ejecuciones realizadas el 14 de diciembre.

No se incluyen credenciales, archivos .env, respaldos de
bases de datos ni conversaciones privadas.

El entorno aislado quedo detenido, conservando sus datos.
