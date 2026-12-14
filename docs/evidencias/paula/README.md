\# Evidencias individuales - Paula Orrego



\## 1. Información general



\- Proyecto: Fundación Sangre Verde.

\- Fecha: 04/12/2026.

\- Responsable: Paula Orrego.

\- Módulo: Coordinador de solicitudes.

\- Rama: fix/coordinador-solicitudes.



\## 2. Modificaciones realizadas



\- Reemplazo de las tarjetas de solicitudes por una tabla.

\- Incorporación de paginación de 10 solicitudes por página.

\- Visualización del total de solicitudes registradas.

\- Incorporación de la fecha y hora de atención.

\- Simplificación de la interfaz del listado de solicitudes.

\- Eliminación del botón redundante de solicitudes para asignar.

\- Conservación del acceso al detalle y a las notificaciones.

\- Actualización de la rama con los últimos cambios de main.



\## 3. Archivos modificados



\- applications/solicitudes/views.py

\- applications/solicitudes/templates/solicitudes/coordinador\_lista.html

\- applications/solicitudes/templates/solicitudes/solicitud\_detalle.html



\## 4. Pruebas realizadas



| Fecha | Prueba | Resultado |

|---|---|---|

| 04/12/2026 | Visualización del listado en formato de tabla | Aprobada |

| 04/12/2026 | Acceso al detalle de una solicitud | Aprobada |

| 04/12/2026 | Visualización del estado de la solicitud | Aprobada |

| 04/12/2026 | Visualización de solicitud sin cita registrada | Aprobada |

| 04/12/2026 | Visualización de la paginación con una solicitud | Aprobada |

| 04/12/2026 | Acceso a la sección de notificaciones | Aprobada |

| 04/12/2026 | Comprobación del sistema mediante Django check | Sin errores |

| 04/12/2026 | Comprobación de migraciones | Sin migraciones pendientes |

| 04/12/2026 | Integración de los cambios de main | Sin conflictos |



\## 5. Actividades pendientes



\- Verificar la paginación con más de 10 solicitudes.

\- Completar las pruebas de acceso por área.

\- Verificar la descarga de documentos adjuntos.

\- Comprobar la integración con el calendario y la reserva de citas.

\- Revisar la unificación de las acciones de aprobación y asignación.

\- Actualizar las historias de usuario correspondientes junto con Belén.

\- Revisar la corrección de la columna fecha\_revision, realizada manualmente en la base de datos local de pruebas.



\## 6. Control de versiones



Se realizaron commits individuales y se subieron las modificaciones a la rama fix/coordinador-solicitudes.



Se creó un Pull Request hacia main, dejando a Sofía como revisora para coordinar la integración.



\## 7. Conclusión



Se completaron las actividades prioritarias correspondientes al 4 de diciembre: implementación de la tabla de solicitudes y paginación.



Las modificaciones permiten visualizar la información de manera más ordenada y simplificar la navegación del módulo del coordinador.



Las funcionalidades pendientes serán verificadas durante las siguientes etapas de desarrollo e integración.

## 8. Actualización de avances - 13/12/2026

- Responsable: Paula Orrego.
- Rama: fix/solicitudes-finales.
- Módulo: Gestión de solicitudes de atención.

### 8.1. Modificaciones realizadas

- Incorporación de solicitudes para titulares y familiares.
- Registro de los datos personales del beneficiario.
- Validación de campos obligatorios y RUT del familiar.
- Corrección de mensajes de validación duplicados.
- Integración del beneficiario registrado con la asignación profesional.

### 8.2. Pruebas funcionales

| Prueba | Resultado |
|---|---|
| Creación de solicitud para titular | Exitosa |
| Creación de solicitud para familiar | Exitosa |
| Validación de campos obligatorios | Exitosa |
| Validación de RUT inválido | Exitosa |
| Aprobación de solicitud | Exitosa |
| Asignación profesional a familiar | Exitosa |
| Prevención de registros duplicados de asignación | Exitosa |
| Filtro de solicitudes pendientes de asignación | Exitosa |
| Notificación de aprobación | Exitosa |
| Visualización de solicitud por el profesional | Exitosa |
| Rechazo de solicitud | Exitosa |
| Notificación de rechazo | Exitosa |
| Descarga autorizada de documentos | Exitosa |
| Bloqueo de descarga no autorizada | Exitosa |
| Restricción de solicitudes por área | Exitosa |
| Bloqueo de acceso directo a otra área | Exitosa |

### 8.3. Pruebas automatizadas

- Verificación de Django: sin errores.
- Módulo de solicitudes: 19 de 19 pruebas exitosas.
- Pruebas generales: 27 de 28 exitosas.
- Se detectó una prueba fallida del módulo de usuarios relacionada con el texto del enlace de administración.
- Resultados obtenidos antes de la última corrección del mensaje de validación del RUT.

### 8.4. Evidencias

Las capturas de las pruebas funcionales y automatizadas se encuentran en esta carpeta, numeradas desde la evidencia 05 hasta la 26.

### 8.5. Pendientes de integración

- Revisar los permisos automáticos del coordinador. Durante las pruebas se asignaron temporalmente permisos en la base de datos local.
- Coordinar la migración 0012_solicitud_beneficiario_registrado.py con las migraciones de Javiera.
- Verificar la integración con el módulo de citas.
- Revisar la prueba fallida del módulo de usuarios.
- Repetir las pruebas automatizadas después de las últimas correcciones y de la integración.
- Validar la paginación con más de 10 solicitudes.
- Crear el Pull Request sin fusionarlo hasta recibir la aprobación correspondiente.

### 8.6. Conclusión

Las pruebas funcionales realizadas permiten verificar el flujo de solicitudes para titulares y familiares, incluyendo su aprobación, rechazo, asignación profesional, notificaciones y restricciones de acceso.

La integración definitiva queda pendiente de la revisión de migraciones, permisos y pruebas generales del equipo.

## 9. Pruebas adicionales y validación de beneficiarios - 13/12/2026

### 9.1. Objetivo

Complementar las pruebas automatizadas del módulo de solicitudes,
verificar el registro de titulares y familiares, revisar posibles
duplicados de beneficiarios e investigar la prueba general fallida.

### 9.2. Revisión de beneficiarios duplicados

Se realizaron consultas sobre la base de datos local de pruebas,
obteniéndose los siguientes resultados:

- No se encontraron duplicados exactos considerando RUT, usuario
  y funcionario titular.
- Se identificó un mismo RUT asociado a dos funcionarios titulares
  diferentes, con vínculos familiares distintos.
- Se comprobó que el sistema utiliza get_or_create() para reutilizar
  beneficiarios existentes.
- Se encuentra pendiente confirmar con el equipo si un familiar
  puede estar asociado a distintos titulares.

No se eliminaron registros ni se modificaron las migraciones.

### 9.3. Nuevas pruebas automatizadas

Se incorporaron nueve pruebas automatizadas en el archivo
applications/solicitudes/tests.py, dentro de la clase
NuevaSolicitudFormularioTests.

| N° | Prueba | Resultado |
|---|---|---|
| 1 | Formulario válido para titular | Aprobada |
| 2 | Formulario válido para familiar | Aprobada |
| 3 | Validación de campos familiares obligatorios | Aprobada |
| 4 | Rechazo de RUT familiar inválido | Aprobada |
| 5 | Normalización del RUT familiar | Aprobada |
| 6 | Creación de solicitud para titular | Aprobada |
| 7 | Creación de solicitud para familiar | Aprobada |
| 8 | Reutilización de familiar del mismo titular | Aprobada |
| 9 | Reutilización del beneficiario titular | Aprobada |

### 9.4. Resultados de las pruebas automatizadas

| Descripción | Resultado |
|---|---|
| Pruebas anteriores del módulo | 19 |
| Nuevas pruebas incorporadas | 9 |
| Total de pruebas del módulo | 28 |
| Pruebas aprobadas del módulo | 28 |
| Pruebas fallidas del módulo | 0 |
| Porcentaje de aprobación del módulo | 100% |
| Pruebas generales ejecutadas | 37 |
| Pruebas generales aprobadas | 36 |
| Pruebas generales fallidas | 1 |
| Porcentaje de aprobación general | 97,3% |

### 9.5. Análisis de la prueba general fallida

Se identificó una prueba fallida correspondiente al módulo
de usuarios.

- Archivo: applications/usuarios/tests.py
- Línea: 158
- Prueba: test_link_usuarios_ve_en_base_como_admin
- Texto esperado: Administración de usuarios y roles.
- Texto mostrado: Administrar usuarios.

Se verificó que el enlace de usuarios se encuentra presente
en el HTML generado. La prueba falla debido a una diferencia
entre el texto esperado y el contenido actual de la interfaz.

Se deja documentado el hallazgo para su revisión con el equipo
responsable, sin modificar el módulo de usuarios.

### 9.6. Evidencias adicionales

| Evidencia | Descripción |
|---|---|
| 28 | Pruebas de formulario para titular y familiar |
| 29 | Pruebas de creación y reutilización de beneficiarios |
| 30 | Aprobación de las 28 pruebas de solicitudes |
| 31 | Identificación del error del módulo de usuarios |
| 32 | Resultado general de las 37 pruebas |

### 9.7. Pendientes de integración

- Coordinar la resolución del conflicto en views.py con Sofía.
- Coordinar la migración de unión con las migraciones de Javiera.
- Verificar los permisos automáticos del coordinador del PR #112.
- Confirmar los criterios de aceptación de la HU03 con Stefania.
- Definir la regla de asociación de familiares a distintos titulares.
- Coordinar la revisión de la prueba fallida del módulo de usuarios.
- Repetir las pruebas generales después de la integración.

### 9.8. Conclusión

Las 28 pruebas automatizadas del módulo de solicitudes fueron
aprobadas satisfactoriamente. Se verificó la creación de solicitudes
para titulares y familiares, la validación del RUT y la reutilización
de beneficiarios en solicitudes sucesivas del mismo titular

Se mantienen pendientes las actividades de integración y coordinación
con el equipo. El Pull Request #121 permanece sujeto a revisión,
sin realizar una fusión directa con main.

## 10. Actualización de evidencias HU07 y HU08 - 13/12/2026

Se incorporaron las evidencias actualizadas proporcionadas por
Javiera, correspondientes a las pruebas realizadas el 13/12/2026,
con las pantallas de la versión de entrega final.

### 10.1. Historias de usuario actualizadas

| Historia | Descripción | Evidencias |
|---|---|---|
| HU07 | Consultar solicitudes asignadas y contactar al solicitante | 3 capturas |
| HU08 | Registrar y consultar atenciones realizadas | 5 capturas |

### 10.2. Ubicación de las evidencias

- [HU07](historias_usuario/HU07/README.md)
- [HU08](historias_usuario/HU08/README.md)

### 10.3. Observaciones

Se incorporaron ocho capturas actualizadas y dos archivos README,
manteniendo el formato y la cantidad de evidencias anteriores.

Esta actualización corresponde exclusivamente a documentación
y evidencias funcionales, sin modificaciones al código fuente,
migraciones ni lógica del sistema.

## 11. Validación del requerimiento de beneficiarios familiares - 14/12/2026

### 11.1. Objetivo

Confirmar con el cliente la regla de negocio relacionada con
el registro de beneficiarios familiares asociados a distintos
titulares.

### 11.2. Respuesta del cliente

Mediante una comunicación de audio recibida el 14/12/2026,
el cliente confirmó que un hijo puede estar asociado tanto
al padre como a la madre. Sin embargo, es suficiente que uno
de ellos realice el registro.

### 11.3. Reglas de negocio validadas

- Permitir la asociación de un familiar con distintos titulares.
- Evitar registros duplicados innecesarios.
- No exigir que ambos padres registren al mismo hijo.
- Permitir la reutilización de beneficiarios existentes.
- No impedir automáticamente la asociación con otro titular
  por la existencia previa del mismo RUT.

### 11.4. Evidencia de validación

- Evidencia N.º 33.
- Archivo: 33_validacion_cliente_beneficiarios.m4a
- Fecha de recepción: 14/12/2026.
- Medio: WhatsApp.
- Fuente: Cliente de Fundación Sangre Verde.
- Resguardo: Archivo almacenado fuera del repositorio
  para preservar la privacidad de la comunicación.

### 11.5. Consideraciones para la integración

La implementación actual permite reutilizar beneficiarios
asociados al mismo titular.

Se encuentra pendiente revisar la asociación de un mismo
beneficiario con distintos titulares, evitando duplicidades
innecesarias y garantizando el acceso autorizado.

Esta validación será considerada durante la integración
del Pull Request #121 y las pruebas correspondientes.

## 12. Mejora de usabilidad del formulario - 14/12/2026

Se incorporó una mejora dinámica en el formulario de solicitudes
para facilitar su utilización y reducir la cantidad de campos
visibles cuando no son necesarios.

### 12.1. Funcionalidades incorporadas

- Visualización condicional de los datos familiares.
- Ocultamiento de campos familiares al seleccionar «Para mí».
- Activación de campos obligatorios al seleccionar «Para un familiar».
- Conservación de los datos al cambiar de opción sin recargar la página.

### 12.2. Pruebas funcionales realizadas

| Prueba | Resultado |
|---|---|
| Ocultamiento de campos familiares | Aprobada |
| Visualización de los cuatro campos familiares | Aprobada |
| Conservación de datos al cambiar de opción | Aprobada |

### 12.3. Evidencias

- 34_formulario_dinamico_titular.png
- 35_formulario_dinamico_familiar.png
- 36_conservacion_datos_familiar.png

### 12.4. Justificación

La mejora busca disminuir la confusión durante el ingreso de
solicitudes, especialmente en personas mayores, facilitando una
interacción más sencilla e intuitiva con la plataforma.