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
- Prevención de beneficiarios titulares duplicados.
- Normalización del RUT desde el administrador de Django.
- Protección de registros existentes mediante la migración 0017.
- Confirmación de las cuatro áreas oficiales con el cliente.
- Activación y desactivación manual de áreas de atención.
- Restricción de nuevas solicitudes en áreas congeladas.
- Conservación de solicitudes y atenciones anteriores.
- Gestión de reservas y asignaciones en áreas congeladas.
- Validación de permisos y privacidad entre áreas.

## 5. Resultados de pruebas automatizadas

Actualización del 15/12/2026.

| Conjunto de pruebas | Cantidad |
|---|---:|
| Pruebas generales iniciales | 180 |
| Notificaciones por correo electrónico | 15 |
| Unicidad y concurrencia de familiares | 6 |
| Unicidad de titulares y normalización del RUT | 16 |
| Configuración de áreas oficiales | 16 |
| Gestión de áreas congeladas | 10 |
| Asignación profesional en áreas congeladas | 4 |
| **Total** | **247** |

| Indicador | Resultado |
|---|---:|
| Pruebas ejecutadas | 247 |
| Pruebas aprobadas | 247 |
| Fallos | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 141,535 segundos |

Los resultados corresponden a la ejecución local de la
suite automatizada del proyecto mediante Docker Compose
y PostgreSQL en el entorno aislado pruebas-paula.

Se incorporaron 46 pruebas adicionales respecto de la
ejecución anterior de 201 pruebas.

Se verificó la prevención de beneficiarios duplicados,
la normalización del RUT, la conservación de registros
existentes y la gestión de áreas de atención conforme
a los requerimientos confirmados por el cliente.

Las evidencias correspondientes se encuentran en los
apartados 28, 29, 30 y 31 de la
[documentación general](../README.md).

## 6. Verificación documental

Se realizó una comprobación de las referencias locales de
imágenes incorporadas en los documentos README mediante
Markdown.

La revisión no detectó imágenes faltantes entre las
referencias comprobadas.

## 7. Pendientes de coordinación y validación

### Validaciones completadas

- Confirmación de las cuatro áreas oficiales de atención.
- Confirmación de la lógica de congelamiento con el cliente.
- Configuración de áreas oficiales en el entorno local.
- Validación de la conservación de solicitudes anteriores.
- Corrección de concurrencia de beneficiarios familiares
  y titulares.
- Normalización del RUT en el administrador de Django.
- Aplicación local de las migraciones 0016 y 0017.
- Ejecución satisfactoria de 247 pruebas automatizadas.

### Pendientes de integración

- Revisión independiente de las últimas modificaciones incorporadas al Pull Request número 121.
- Integración de los cambios aprobados a la rama principal.
- Configuración de las áreas oficiales en el entorno
  de integración.
- Validación de la recepción efectiva de correos mediante
  la configuración SMTP institucional.
- Ejecución de pruebas generales posteriores a la
  integración de los módulos.

La implementación de la HU02 corresponde a otra
integrante del equipo, según la distribución de
responsabilidades confirmada por la coordinación
del proyecto.

## 8. Documentación complementaria

Las evidencias técnicas, pruebas de integración, migraciones
y resultados complementarios se encuentran disponibles en
el siguiente documento.

[Consultar documentación general de evidencias](../README.md)

## 9. Consideraciones de privacidad

Las evidencias deben revisarse antes de su publicación para
evitar la exposición de credenciales, datos personales reales
o información confidencial de los beneficiarios.