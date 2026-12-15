# Evidencias individuales de pruebas funcionales

Responsable: Paula Orrego.

Proyecto: Sistema de Gestión Fundación Sangre Verde.

## 1. Objetivo

Documentar las pruebas funcionales realizadas sobre las
18 historias de usuario del proyecto, permitiendo mantener
la trazabilidad de los resultados, incidencias detectadas,
correcciones y validaciones posteriores.

## 2. Alcance de la documentación

Se conservan los resultados originales de las pruebas
documentadas en el Word compartido y se incorporan las
validaciones complementarias realizadas durante el desarrollo
e integración del sistema.

Las pruebas iniciales que presentaron incidencias se mantienen
como antecedentes históricos del proceso de validación.

La HU12 se incluye como evidencia grupal y su autoría
individual corresponde a otra integrante del equipo.

## 3. Índice de historias de usuario

| Historia | Funcionalidad | Imágenes referenciadas |
|---|---|---:|
| [HU01](HU01/README.md) | Registro de cuentas | 21 |
| [HU02](HU02/README.md) | Consulta y actualización de datos personales | 3 |
| [HU03](HU03/README.md) | Solicitudes de atención | 26 |
| [HU04](HU04/README.md) | Consulta y revisión de solicitudes | 11 |
| [HU05](HU05/README.md) | Evaluación y comunicación de estados | 12 |
| [HU06](HU06/README.md) | Asignación de profesionales | 9 |
| [HU07](HU07/README.md) | Consulta de solicitudes asignadas | 3 |
| [HU08](HU08/README.md) | Gestión de atenciones | 5 |
| [HU09](HU09/README.md) | Accesos y permisos | 4 |
| [HU10](HU10/README.md) | Postulación de voluntarios | 6 |
| [HU11](HU11/README.md) | Evaluación de voluntarios | 6 |
| [HU12](HU12/README.md) | Información para aportes | 1 |
| [HU13](HU13/README.md) | Aportes mensuales | 7 |
| [HU14](HU14/README.md) | Banco de permutas | 12 |
| [HU15](HU15/README.md) | Coincidencias de permutas | 3 |
| [HU16](HU16/README.md) | Información institucional | 3 |
| [HU17](HU17/README.md) | Gestión de publicaciones | 2 |
| [HU18](HU18/README.md) | Indicadores y reportes | 4 |
| **Total** | **18 historias de usuario** | **138** |

Las cantidades corresponden a las referencias de imágenes
incluidas en los documentos de cada historia de usuario.
Una misma evidencia puede utilizarse en distintas validaciones.

## 4. Validaciones complementarias del módulo de solicitudes

Durante la integración se realizaron las siguientes
comprobaciones adicionales.

- Registro de solicitudes para titulares y familiares.
- Validación y reutilización de beneficiarios.
- Validación de documentos adjuntos.
- Generación de comprobantes de recepción.
- Restricción de acceso a comprobantes de otros titulares.
- Consulta administrativa de solicitudes.
- Validación de permisos automáticos del coordinador.
- Restricciones de acceso según el área de atención.
- Aprobación y rechazo de solicitudes.
- Generación de notificaciones internas.
- Implementación de notificaciones por correo electrónico.
- Asignación y visualización de solicitudes por profesionales.
- Integración del módulo de reserva de horas.
- Registro de solicitudes en áreas sin profesionales disponibles.
- Prevención de beneficiarios duplicados por titular y RUT.
- Registro del mismo beneficiario por distintos titulares.
- Validación de solicitudes simultáneas.
- Verificación de registros existentes antes de aplicar la migración 0016.

## 5. Resultados de pruebas automatizadas

| Indicador | Resultado |
|---|---:|
| Pruebas generales anteriores | 180 |
| Pruebas de notificaciones | 15 |
| Pruebas de unicidad y concurrencia de beneficiarios | 6 |
| Total de pruebas ejecutadas | 201 |
| Pruebas aprobadas | 201 |
| Fallos | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |

Los resultados corresponden a la ejecución local de la
suite automatizada del proyecto mediante Docker.

La última ejecución se realizó después de incorporar
la migración 0016 y la restricción de unicidad de
beneficiarios por titular y RUT.

Se verificó que las solicitudes simultáneas no generen
beneficiarios duplicados y que distintos titulares puedan
registrar al mismo familiar.

Tiempo de ejecución general: 127,542 segundos.

Las evidencias de esta validación se encuentran en el
apartado 27 de la [documentación general](../README.md).

## 6. Verificación documental

Se realizó una comprobación de las referencias locales de
imágenes incorporadas en los documentos README mediante
Markdown.

La revisión no detectó imágenes faltantes entre las
referencias comprobadas.

## 7. Pendientes de coordinación y validación

- Confirmar las cuatro áreas oficiales de atención con
  el cliente y comprobar su disponibilidad en el sistema.
- Validar la recepción efectiva de correos electrónicos
  mediante la configuración SMTP general.
- Coordinar con los responsables de cada módulo las
  validaciones funcionales pendientes.
- Completar la revisión independiente del PR #121.

La implementación de la HU02 corresponde a otra integrante
del equipo, según la distribución de responsabilidades
confirmada por la coordinación del proyecto.

## 8. Documentación complementaria

Las evidencias técnicas, pruebas de integración, migraciones
y resultados complementarios se encuentran disponibles en
el siguiente documento.

[Consultar documentación general de evidencias](../README.md)

## 9. Consideraciones de privacidad

Las evidencias deben revisarse antes de su publicación para
evitar la exposición de credenciales, datos personales reales
o información confidencial de los beneficiarios.