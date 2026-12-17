# Regularización de RUT ficticios y prueba de migraciones 0016 y 0017

**Fundación Sangre Verde · Solicitudes · Paula Orrego · 16 de diciembre de 2026**

## Resultado

En PostgreSQL 16, dentro de Docker, se aplicaron las migraciones 0016 y 0017 sobre una muestra controlada de 11 casos ficticios. Django confirmó ambas migraciones y se verificaron las dos restricciones de unicidad. El ensayo se realizó en una base independiente. La regularización de la base local afectada de otra integrante sigue pendiente de revisión propia.

## Procedimiento y evidencias

1. **Respaldo preventivo (121–123).** Se restauró el respaldo local en un contenedor aislado. Origen y copia coincidieron en 3 beneficiarios, 8 solicitudes, 2 solicitudes de atención, 2 atenciones y 54 registros de migraciones. La copia ya tenía aplicadas 0016 y 0017. Sus tres beneficiarios cumplían el formato comprobado.
2. **Preparación (124–127).** Se creó una segunda base vacía y se aplicaron las migraciones de solicitudes hasta 0015 y sus dependencias. Se generaron 11 casos ficticios con referencias conocidas. Se ejecutaron los verificadores previos de 0016 y 0017. Antes de corregir se respaldó la muestra y se restauró en una tercera base. Se confirmaron 11 usuarios, 11 beneficiarios y 11 solicitudes.
3. **Revisión (128–129).** Se contrastaron los casos con las referencias predefinidas del ensayo. Diez presentaban un dígito verificador distinto y uno solo requería quitar puntos. Los grupos evaluados por ambas migraciones se superponen. Los 10 y 8 hallazgos corresponden a 11 casos distintos.
4. **Simulación (130).** Dentro de una transacción se actualizaron 11 filas y se comprobaron 11 coincidencias con las referencias y 11 solicitudes. Tras ejecutar ROLLBACK, los 11 registros volvieron a presentar puntos en el formato.
5. **Confirmación (131).** Se repitió la operación en la base controlada, comprobando los tres conteos y las 11 referencias antes de COMMIT. Los 11 RUT cumplieron el formato esperado.
6. **Migraciones (132).** Se verificó que el plan incluyera únicamente 0016 y 0017 hacia adelante. Se aplicaron las dos y se comprobó su registro con showmigrations. La inspección de la base confirmó la unicidad de ambos índices.

## Comparación de la muestra controlada

| Indicador | Antes | Después |
|---|---:|---:|
| Usuarios | 11 | 11 |
| Beneficiarios | 11 | 11 |
| Solicitudes | 11 | 11 |
| Formatos inconsistentes en el ámbito de 0016 | 10 | 0 |
| Formatos inconsistentes en el ámbito de 0017 | 8 | 0 |
| Duplicados detectados por los verificadores | 0 | 0 |
| Migraciones 0016 y 0017 aplicadas | 0 | 2 |

Los verificadores de ambas migraciones pasaron al aplicar las restricciones. Se comprobó la unicidad de `uniq_beneficiario_titular_rut` y `uniq_beneficiario_usuario_rut`. La verificación final comparó conteos, sin cotejar individualmente todos los vínculos posteriores.

## Condiciones para repetirlo en otro entorno local

- Identificar el proyecto y la base afectada. Pausar escrituras, generar un respaldo privado con pg_dump y verificarlo restaurándolo con pg_restore en una base aislada. Comparar conteos y vínculos antes de intervenir.
- Revisar cada caso con una referencia fiable y su identificador interno. En este ensayo los nombres eran etiquetas sintéticas únicas. No usar nombres, el RUT de un titular ni un dígito calculado para inferir la identidad de un familiar. Si existe incertidumbre o una colisión, detenerse y solicitar revisión.
- Ensayar primero en la copia con una transacción y ROLLBACK. Comparar las filas previstas, sus vínculos y los conteos. Confirmar únicamente los cambios revisados. Conservar los registros y los archivos de migración existentes.
- Verificar el plan de Django, aplicar las migraciones pendientes en la copia y comprobar restricciones, conteos y relaciones. Documentar resultados antes de decidir con el equipo si se interviene el entorno afectado.
- Mantener respaldos, credenciales y correspondencias individuales fuera del repositorio. Compartir solo resultados agregados y capturas revisadas.
