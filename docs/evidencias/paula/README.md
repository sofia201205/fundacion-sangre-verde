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

El 14/12/2026, tras la revisión de los requerimientos
del cliente y la coordinación con la responsable de
integración del proyecto, se acordó mantener el modelo
actual de beneficiarios familiares para esta entrega.

Se establecieron las siguientes condiciones:

- Mantener la normalización y validación del RUT.
- Evitar registros duplicados de un mismo beneficiario
  familiar dentro del mismo titular.
- Permitir la reutilización de beneficiarios previamente
  registrados por el mismo titular.
- Garantizar la privacidad de la información entre titulares.
- No establecer una restricción global de unicidad del RUT.
- No incorporar una relación adicional entre beneficiarios
  y titulares para esta entrega.

### 11.6. Limitación conocida del modelo actual

El modelo actual permite que un beneficiario familiar
esté registrado de manera independiente por distintos
titulares.

En consecuencia, si ambos padres registran al mismo hijo,
pueden generarse dos registros asociados a titulares
diferentes, aun cuando correspondan al mismo RUT.

Esta limitación fue identificada y aceptada para el
alcance de la presente entrega, considerando que el
cliente confirmó que es suficiente que uno de los
padres realice el registro.

### 11.7. Validaciones pendientes de integración

- Verificar la prevención de registros duplicados dentro
  del mismo titular.
- Comprobar la reutilización de beneficiarios existentes.
- Verificar el aislamiento de la información privada
  entre distintos titulares.
- Ejecutar las pruebas generales después de la
  integración de las migraciones correspondientes.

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

## 13. Implementación y validación del comprobante de solicitud – 14/12/2026

### 13.1. Objetivo

Completar el criterio de aceptación de la HU03 correspondiente
a la generación de un comprobante después del registro exitoso
de una solicitud de atención.

### 13.2. Funcionalidades implementadas

- Generación automática del comprobante.
- Identificador único de la solicitud.
- Visualización de fecha y hora de registro.
- Identificación del beneficiario y área de atención.
- Visualización del estado inicial «Recibida».
- Consulta posterior desde Mis solicitudes.
- Impresión y almacenamiento en PDF mediante el navegador.
- Restricción de acceso según el titular autenticado.

La implementación utiliza los datos existentes del modelo
Solicitud, sin requerir migraciones adicionales para
esta funcionalidad.

### 13.3. Pruebas funcionales realizadas

| Prueba | Resultado |
|---|---|
| Visualización del listado con comprobantes | Aprobada |
| Consulta de comprobante existente | Aprobada |
| Impresión y almacenamiento en PDF | Aprobada |
| Generación automática al enviar una solicitud | Aprobada |
| Asociación del comprobante con el titular | Aprobada |
| Restricción de acceso sin autenticación | Aprobada |

### 13.4. Evidencias

- 39_listado_solicitudes_comprobante.png
- 40_comprobante_solicitud.png
- 41_vista_previa_comprobante_pdf.png
- 42_generacion_automatica_comprobante.png
- 43_validacion_comprobante_titular.png
- 44_comprobante_acceso_sin_autenticacion.png

## 14. Validación del registro y habilitación de cuentas – 14/12/2026

### 14.1. Objetivo

Verificar el funcionamiento del registro público de
solicitantes y el proceso de habilitación administrativa
correspondiente a la HU01.

### 14.2. Pruebas realizadas

| Prueba | Resultado |
|---|---|
| Acceso al formulario de registro público | Aprobada |
| Registro de una nueva cuenta | Aprobada |
| Registro inicial con cuenta deshabilitada | Aprobada |
| Bloqueo de inicio de sesión antes de aprobación | Aprobada |
| Deshabilitación desde el panel de la Fundación | Aprobada |
| Habilitación desde el panel de la Fundación | Aprobada |
| Sincronización de los estados de ambas cuentas | Aprobada |
| Inicio de sesión posterior a la habilitación | Aprobada |

### 14.3. Observación técnica

Durante las pruebas se identificó que la modificación
manual del estado de cuenta desde el administrador de
Django no sincronizó automáticamente el estado de
autenticación del usuario.

Posteriormente, se realizó el procedimiento de
deshabilitación y habilitación desde el módulo
Usuarios y roles de la plataforma de la Fundación.

Se comprobó que este procedimiento sincroniza los campos
estado_cuenta e is_active, permitiendo posteriormente
el inicio de sesión.

Se recomienda utilizar el módulo Usuarios y roles para
la habilitación de cuentas y revisar la posibilidad de
evitar inconsistencias desde el administrador de Django.

### 14.4. Evidencias

- 45_formulario_registro_publico.png
- 46_registro_publico_exitoso.png
- 47_bloqueo_cuenta_pendiente.png
- 48_validacion_cuenta_deshabilitada.png
- 49_inconsistencia_habilitacion_cuenta.png
- 50_cuenta_deshabilitada_panel_fundacion.png
- 51_cuenta_habilitada_panel_fundacion.png
- 52_sincronizacion_cuenta_habilitada.png
- 53_inicio_sesion_cuenta_habilitada.png

## 15. Validación de privacidad entre titulares – 14/12/2026

### 15.1. Objetivo

Comprobar que los solicitantes solamente puedan consultar
las solicitudes y comprobantes asociados a su propia cuenta.

### 15.2. Procedimiento

Se utilizaron dos cuentas independientes con rol Solicitante
en el entorno local de pruebas.

La primera cuenta disponía de solicitudes registradas.
La segunda cuenta fue creada mediante el registro público
y habilitada desde el panel administrativo de la Fundación.code docs/evidencias/paula/historias_usuario/HU01/README.md

Se verificó que la segunda cuenta no visualizara las
solicitudes de la primera y se comprobó la restricción
de acceso directo al comprobante de la solicitud N.º 7.

### 15.3. Resultados

| Prueba | Resultado |
|---|---|
| Aislamiento del listado de solicitudes | Aprobada |
| Restricción de acceso directo a comprobante ajeno | Aprobada |
| Protección de datos del beneficiario en el comprobante | Aprobada |

El sistema impidió la visualización del comprobante ajeno
mediante una respuesta de recurso no encontrado, sin
exponer los datos personales de la solicitud.

### 15.4. Evidencias

- 54_privacidad_listado_solicitudes.png
- 55_bloqueo_comprobante_otro_titular.png

### 15.5. Estado de las validaciones

| Actividad | Estado |
|---|---|
| Validación automatizada de redirección al comprobante | Completada |
| Prevención de duplicados familiares por titular en los casos probados | Aprobada |
| Privacidad de comprobantes entre titulares | Aprobada |
| Disponibilidad de las cuatro áreas oficiales | Pendiente de coordinación |
| Migración de unión posterior al PR #120 | Completada |
| Ejecución de pruebas generales de integración | Aprobada |

## 16. Integración de migraciones – 14/12/2026

### 16.1. Objetivo

Integrar las funcionalidades de solicitudes de atención,
registro de beneficiarios, generación de comprobantes y
reserva de horas, manteniendo la compatibilidad con los
cambios incorporados en la rama principal del proyecto.

### 16.2. Resolución de conflictos

Después de la integración del PR #120 en main, se actualizó
la rama de integración y se resolvió el conflicto existente
en el archivo mis_solicitudes.html.

Se conservaron ambas funcionalidades:

- Consulta del comprobante de solicitud.
- Consulta y reserva de horas de atención.

La tabla de solicitudes quedó organizada en siete columnas,
permitiendo visualizar ambas funcionalidades de manera
independiente.

### 16.3. Migración de unión

Se generó la siguiente migración mediante Django:

0015_merge_20261214_1843.py

Esta migración establece las siguientes dependencias:

- 0012_solicitud_beneficiario_registrado.
- 0014_atencion_no_realizada.

La migración de unión no incorpora operaciones adicionales
sobre la estructura de las tablas.

### 16.4. Verificaciones realizadas

| Verificación | Resultado |
|---|---|
| Reconstrucción de la imagen Docker | Exitosa |
| Verificación de configuración de Django | Sin errores |
| Detección de cambios sin migraciones | Sin cambios pendientes |
| Revisión del plan de migraciones | Exitosa |
| Aplicación de migraciones | Exitosa |
| Verificación de migraciones de solicitudes | Todas aplicadas |

### 16.5. Evidencias

- [56. Migración de unión](56_migracion_union_0015.png)
- [57. Verificación del plan de migraciones](57_verificacion_plan_migraciones.png)
- [58. Migraciones aplicadas](58_migraciones_aplicadas_correctamente.png)

## 17. Pruebas automatizadas de integración – 14/12/2026

### 17.1. Primera ejecución

Se ejecutaron las pruebas automatizadas generales del
proyecto mediante Docker y Django.

| Resultado | Cantidad |
|---|---:|
| Pruebas ejecutadas | 180 |
| Pruebas aprobadas | 178 |
| Pruebas fallidas | 2 |
| Porcentaje de aprobación | 98,89 % |

Las pruebas fallidas correspondían a:

- test_creacion_solicitud_titular.
- test_creacion_solicitud_familiar.

Ambas pruebas esperaban una redirección al listado de
solicitudes después del registro.

Debido a la incorporación del comprobante solicitado
en la HU03, el comportamiento esperado cambió hacia
la visualización automática del comprobante generado.

### 17.2. Correcciones realizadas

Se actualizaron las dos pruebas automatizadas para
comprobar la redirección al comprobante correspondiente
al identificador de la solicitud creada.

Se conservaron las validaciones existentes relacionadas
con el beneficiario, titular, parentesco y estado inicial.

Posteriormente, se ejecutaron individualmente ambas
pruebas corregidas, obteniendo resultados satisfactorios.

### 17.3. Resultado final

Se ejecutó nuevamente la totalidad de las pruebas
automatizadas del proyecto.

| Resultado | Cantidad |
|---|---:|
| Pruebas ejecutadas | 180 |
| Pruebas aprobadas | 180 |
| Pruebas fallidas | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 131,229 segundos |

Resultado general: APROBADO.

### 17.4. Evidencias

- [59. Primera ejecución de pruebas generales](59_pruebas_generales_178_aprobadas.png)
- [60. Pruebas corregidas del comprobante](60_pruebas_corregidas_comprobante.png)
- [61. Resultado final de las 180 pruebas](61_pruebas_generales_180_aprobadas.png)

## 18. Validación funcional posterior a la integración

### 18.1. Objetivo

Comprobar que las funcionalidades de comprobante y
reserva de horas puedan utilizarse desde el listado
de solicitudes después de integrar los cambios del equipo.

### 18.2. Resultados

| Prueba realizada | Resultado |
|---|---|
| Visualización de las siete columnas | Aprobada |
| Visualización del botón Ver comprobante | Aprobada |
| Consulta del comprobante de solicitud aprobada | Aprobada |
| Visualización del estado inicial Recibida | Aprobada |
| Regreso al listado de solicitudes | Aprobada |
| Visualización del botón Reservar hora | Aprobada |
| Acceso al módulo de reserva | Aprobada |
| Identificación del profesional asignado | Aprobada |
| Confirmación de reserva de hora | No verificable por falta de disponibilidad |

### 18.3. Observaciones

Se comprobó que una solicitud aprobada permite consultar
su comprobante de recepción y acceder al módulo de reserva
de horas desde la misma interfaz.

Durante la prueba, el profesional asignado no disponía
de horarios libres para las próximas dos semanas, por lo
que no fue posible completar una reserva desde dicha cuenta.

### 18.4. Evidencias

- [62. Integración de comprobante y reserva de horas](62_integracion_comprobante_reserva_hora.png)
- [63. Comprobante de solicitud aprobada](63_comprobante_solicitud_aprobada.png)
- [64. Acceso al módulo de reserva](64_acceso_reserva_hora.png)

## 19. Conclusión de la integración

La integración local permitió conservar las funcionalidades
de registro de solicitudes para titulares y familiares,
validación de datos, generación de comprobantes,
protección de información entre titulares y acceso
al módulo de reserva de horas.

Se resolvieron los conflictos de código y migraciones
identificados durante el proceso.

Las 180 pruebas automatizadas ejecutadas finalizaron
satisfactoriamente en el entorno local de integración.

Los aspectos pendientes identificados durante esta etapa
fueron abordados mediante las validaciones posteriores
documentadas en las secciones siguientes.

La disponibilidad de las cuatro áreas oficiales permanece
sujeta a confirmación con el cliente.

## 20. Validación de permisos automáticos del coordinador – 14/12/2026

  ## 20. Validación de permisos automáticos del coordinador - 14/12/2026

### 20.1. Objetivo

Verificar la asignación automática de permisos del coordinador,
la vinculación con su área de atención y las restricciones
de acceso entre áreas, conforme a las observaciones del PR #121
y los cambios incorporados mediante el PR #112.

### 20.2. Validaciones realizadas

| Validación | Resultado |
|---|---|
| Asignación automática de permisos al coordinador | Aprobada |
| Vinculación con el área correspondiente | Aprobada |
| Permiso de visualización de solicitudes | Aprobada |
| Permiso de modificación de solicitudes | Aprobada |
| Ausencia de privilegios de superusuario y staff | Aprobada |
| Visualización de citas de su propia área | Aprobada |
| Restricción de acceso a solicitudes de otras áreas | Aprobada |
| Bloqueo de acceso directo a detalles de otra área (404) | Aprobada |
| Restricción de acceso del profesional al panel del coordinador (403) | Aprobada |
| Retiro de permisos al cambiar de rol | Aprobada |
| Rechazo de roles que requieren área sin área asignada | Aprobada |

### 20.3. Resultados de las pruebas automatizadas

Se ejecutaron conjuntamente las pruebas de gestión de usuarios
y de visualización de citas por parte del coordinador en el
entorno local de integración mediante Docker.

| Resultado | Cantidad |
|---|---|
| Pruebas ejecutadas | 21 |
| Pruebas aprobadas | 21 |
| Pruebas fallidas | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 21,692 segundos |

Estas pruebas forman parte de las 180 pruebas generales
ejecutadas anteriormente y fueron repetidas de manera
específica para verificar las observaciones de revisión.

### 20.4. Evidencia

- [65. Validación de permisos automáticos del coordinador](65_validacion_permisos_automaticos_coordinador.png)

### 20.5. Conclusión

Se comprobó mediante pruebas automatizadas que el sistema
asigna los permisos correspondientes al rol de coordinador
sin requerir su asignación manual.

Asimismo, se verificaron las restricciones de acceso entre
áreas y la separación de privilegios entre coordinadores
y profesionales.

## 21. Validación integral del flujo de reserva de horas – 14/12/2026

### 21.1. Objetivo

Comprobar la integración entre el módulo de solicitudes de
atención y el módulo profesional de disponibilidad y reserva
de horas, verificando el funcionamiento desde los perfiles
de solicitante, profesional y administrador general.

### 21.2. Configuración de disponibilidad profesional

Se inició sesión con la cuenta del profesional de prueba
y se configuraron los siguientes horarios de atención.

| Parámetro | Configuración |
|---|---|
| Días de atención | Martes y miércoles |
| Hora de inicio | 09:00 |
| Hora de término | 13:00 |
| Duración de cada cita | 1 hora |
| Espacios disponibles por día | 4 |

Resultado: Aprobado.

![Disponibilidad profesional](74_configuracion_disponibilidad_profesional.png)

### 21.3. Visualización de horarios disponibles

Se ingresó con la cuenta del solicitante y se seleccionó
la opción Reservar hora de la solicitud N.º 4, correspondiente
al área de Psicología.

El sistema presentó los días y horarios disponibles del
profesional asignado para las próximas dos semanas.

Resultado: Aprobado.

![Horarios disponibles](75_solicitante_visualiza_horarios_disponibles.png)

### 21.4. Confirmación de reserva

Se seleccionó una hora disponible y se confirmó la reserva
desde el perfil del solicitante.

| Campo | Resultado |
|---|---|
| Solicitud | N.º 4 |
| Beneficiaria | Camila Prueba Familiar |
| Área | Psicología |
| Profesional | Profesional Prueba |
| Fecha de atención | 15/12/2026 |
| Hora de atención | 10:00 |

El sistema mostró el mensaje «Tu hora quedó reservada»
y presentó la opción de cambiar la hora.

Resultado: Aprobado.

![Confirmación de reserva](76_confirmacion_reserva_hora_exitosa.png)

### 21.5. Verificación desde el perfil del solicitante

Se regresó al módulo Mis solicitudes y se comprobó que
la fecha y hora reservadas quedaron asociadas a la
solicitud correspondiente.

Resultado: Aprobado.

![Reserva en Mis solicitudes](77_mis_solicitudes_hora_reservada.png)

### 21.6. Verificación desde el perfil profesional

Se inició sesión con la cuenta del profesional asignado
y se consultó la agenda del martes 15 de diciembre.

Se comprobó que la cita de la beneficiaria aparecía
registrada a las 10:00 horas.

Resultado: Aprobado.

![Agenda profesional](78_agenda_profesional_reserva_confirmada.png)

### 21.7. Verificación desde el administrador general

Se ingresó al listado de solicitudes de atención mediante
la cuenta del administrador general.

Se comprobó que la solicitud N.º 4 presentaba la fecha
y hora de atención correspondientes a la reserva realizada.

Resultado: Aprobado.

![Reserva desde administrador](79_administrador_visualiza_reserva_confirmada.png)

### 21.8. Resultados finales

| Validación | Resultado |
|---|---|
| Configuración de disponibilidad profesional | Aprobada |
| Visualización de horarios disponibles | Aprobada |
| Confirmación de reserva | Aprobada |
| Visualización desde el solicitante | Aprobada |
| Visualización desde el profesional | Aprobada |
| Visualización desde el administrador | Aprobada |

Total: 6 de 6 validaciones aprobadas.

### 21.9. Conclusión

Se completó satisfactoriamente la validación manual de
reserva de horas que había quedado pendiente por falta
de disponibilidad profesional.

Se comprobó la integración del módulo de solicitudes
con las funcionalidades incorporadas mediante el PR #120,
verificando la correspondencia de la información entre
los tres perfiles evaluados en el entorno local.git status --short

## 22. Validación de solicitudes en áreas sin profesionales – 14/12/2026

### 22.1. Objetivo

Comprobar que los solicitantes puedan registrar solicitudes
de atención en áreas activas que todavía no cuentan con
profesionales disponibles, manteniendo la solicitud pendiente
de gestión e impidiendo la reserva de horas hasta contar
con un profesional asignado.

### 22.2. Verificación de áreas disponibles

Se realizó una consulta de lectura en la base de datos local
para identificar las áreas existentes y la cantidad de
profesionales activos asociados.

| Área | Estado | Profesionales activos |
|---|---|---|
| Psicología | Activa | 1 |
| Área de prueba | Activa | 0 |

Se utilizó el Área de prueba para simular el escenario
de un área sin profesionales disponibles.

![Verificación de áreas](80_verificacion_areas_sin_profesionales.png)

### 22.3. Selección de un área sin profesionales

Se inició sesión con una cuenta de solicitante y se accedió
al formulario de solicitud de atención.

Se comprobó que el sistema permite seleccionar un área activa
aunque no tenga profesionales asociados.

Resultado: Aprobado.

![Selección del área](81_seleccion_area_sin_profesionales.png)

### 22.4. Registro de la solicitud

Se completó el formulario y se envió la solicitud correspondiente
al área sin profesionales activos.

El sistema registró correctamente la solicitud N.º 8 y generó
su comprobante de recepción.

Resultado: Aprobado.

![Comprobante](82_comprobante_solicitud_area_sin_profesionales.png)

### 22.5. Verificación del estado de la solicitud

Se accedió al módulo Mis solicitudes y se comprobó
el comportamiento del registro creado.

| Campo | Resultado |
|---|---|
| Solicitud | N.º 8 |
| Área | Área de prueba |
| Estado | Recibida |
| Hora de atención | Esperando asignación |
| Botón Reservar hora | No disponible |

La solicitud permanece registrada y pendiente de gestión
hasta que se realice la revisión y asignación correspondiente.

Resultado: Aprobado.

![Esperando asignación](83_solicitud_sin_profesional_esperando_asignacion.png)

### 22.6. Restricción de reserva mediante acceso directo

Se intentó acceder directamente a la dirección de reserva
de horas correspondiente a la solicitud N.º 8.

El sistema mostró el siguiente mensaje:

> Aún no puedes reservar.
>
> Cuando la Fundación revise tu solicitud y te asigne
> un profesional, podrás elegir aquí el día y la hora
> de tu atención.

Se comprobó que la interfaz no permite seleccionar horarios
ni confirmar una reserva sin profesional asignado.

Resultado: Aprobado.

![Restricción de reserva](84_bloqueo_reserva_sin_profesional_asignado.png)

### 22.7. Resultados finales

| Validación | Resultado |
|---|---|
| Selección de área sin profesionales | Aprobada |
| Registro de solicitud | Aprobada |
| Generación de comprobante | Aprobada |
| Conservación del estado Recibida | Aprobada |
| Visualización de Esperando asignación | Aprobada |
| Restricción del botón de reserva | Aprobada |
| Restricción de reserva mediante acceso directo | Aprobada |

Total: 7 de 7 validaciones aprobadas.

### 22.8. Conclusión

Se comprobó satisfactoriamente que el sistema permite
registrar solicitudes en áreas activas sin profesionales
disponibles, manteniendo la solicitud pendiente de gestión
e impidiendo la reserva mientras no exista una asignación.

El comportamiento fue verificado sobre la versión integrada
del sistema en el entorno local, sin requerir modificaciones
adicionales al código.

### 22.9. Pendientes de coordinación

- Confirmar con el cliente las cuatro áreas oficiales
  de atención de la Fundación.
- Confirmar la conformidad del cliente con el comportamiento
  validado para las áreas sin profesionales.
- Verificar la disponibilidad de las cuatro áreas oficiales
  una vez configuradas.

## 23. Implementación de notificaciones por correo electrónico

### 23.1. Objetivo

Completar el requerimiento funcional RF14, correspondiente
a la HU05 y a la tarea PAU05 de la Issue #48.

### 23.2. Funcionalidades implementadas

- Generación automática de correos ante cambios de estado.
- Notificación de aprobación y rechazo de solicitudes.
- Prevención de correos duplicados ante estados sin cambios.
- Conservación de las notificaciones internas.
- Protección de información confidencial.
- Manejo de fallos del servicio de correo.
- Utilización de la configuración general de Django.

La implementación se realizó sin incorporar credenciales
ni modificar la configuración SMTP general del proyecto.

### 23.3. Pruebas automatizadas

| Prueba | Resultado |
|---|---|
| Pruebas individuales de correo | 9/9 aprobadas |
| Pruebas adicionales de integración | 5/5 aprobadas |
| Simulación de fallo del correo | 1/1 aprobada |
| Total de nuevas pruebas | 15/15 aprobadas |

Las pruebas utilizaron el sistema de correo en memoria
de Django. La recepción efectiva mediante SMTP permanece
pendiente de validación en el entorno configurado.

### 23.4. Evidencias

- [91. Pruebas automatizadas de correo](91_pruebas_automatizadas_correo_hu05.png)
- [92. Integración de notificaciones](92_integracion_notificaciones_correo_hu05.png)
- [93. Validación de las 15 pruebas](93_pruebas_notificaciones_hu05_15_aprobadas.png)
- [94. Pruebas generales del proyecto](94_pruebas_generales_195_aprobadas.png)

[Consultar documentación completa de la HU05](historias_usuario/HU05/README.md)

## 24. Consolidación de resultados del módulo de solicitudes

### 24.1. Funcionalidades comprobadas

| Funcionalidad | Resultado |
|---|---|
| Registro de solicitudes para titulares | Aprobado |
| Registro de solicitudes para familiares | Aprobado |
| Validación del RUT | Aprobado |
| Reutilización de beneficiarios por titular | Aprobado |
| Validación de documentos adjuntos | Aprobado |
| Generación de comprobantes | Aprobado |
| Impresión y almacenamiento en PDF | Aprobado |
| Privacidad de comprobantes | Aprobado |
| Consulta administrativa | Aprobado |
| Permisos automáticos del coordinador | Aprobado |
| Restricción de acceso por área | Aprobado |
| Protección de documentos adjuntos | Aprobado |
| Conservación del estado durante la consulta | Aprobado |
| Aprobación y rechazo de solicitudes | Aprobado |
| Notificaciones internas | Aprobado |
| Generación de correos en entorno de pruebas | Aprobado |
| Asignación de profesionales | Aprobado |
| Visualización desde el perfil profesional | Aprobado |
| Integración con reserva de horas | Aprobado |
| Solicitudes en áreas sin profesionales | Aprobado |

### 24.2. Resultados generales de integración

| Indicador | Resultado |
|---|---:|
| Pruebas automatizadas ejecutadas | 195 |
| Pruebas aprobadas | 195 |
| Fallos | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 128,067 segundos |

Los resultados corresponden a la ejecución de la suite
automatizada completa en el entorno local de integración.

### 24.3. Trazabilidad de los cambios

| Commit | Descripción |
|---|---|
| 0eb87ea | Integración de comprobantes y reserva de horas |
| f23bfea | Migración de unión y validación de 180 pruebas |
| 6d8b33d | Validación de permisos automáticos |
| 9a47eee | Actualización de evidencias HU04 |
| c0b4536 | Validación de asignación profesional HU06 |
| af694f4 | Validación integral de reserva de horas |
| 033fba4 | Solicitudes en áreas sin profesionales |
| 61ed6f9 | Validación de notificaciones internas HU05 |
| 103d5aa | Implementación de RF14 y notificaciones por correo |

### 24.4. Documentación de historias de usuario

Se consolidaron las evidencias correspondientes a las
18 historias de usuario evaluadas durante el proyecto.

Se conservaron los resultados históricos y las validaciones
posteriores para mantener la trazabilidad de las incidencias
y sus respectivas comprobaciones.

[Consultar índice de historias de usuario](historias_usuario/README.md)

## 25. Observaciones y pendientes de coordinación

### 25.1. Disponibilidad de áreas

Se comprobó que el sistema permite registrar solicitudes
en áreas activas sin profesionales disponibles, manteniendo
la solicitud en estado Recibida y esperando asignación.

Queda pendiente confirmar las cuatro áreas oficiales
y verificar su disponibilidad en el sistema.

### 25.2. Beneficiarios familiares

Se mantiene la reutilización de beneficiarios registrados
por un mismo titular.

Como limitación conocida, un mismo familiar puede contar
con registros independientes asociados a distintos titulares,
conforme al alcance adoptado para esta entrega.

### 25.3. Identificación de solicitudes

Se verificó la vinculación entre los modelos Solicitud
y SolicitudAtencion.

Se recomienda unificar la numeración presentada a los
distintos perfiles para facilitar la trazabilidad visual.

### 25.4. Notificaciones por correo electrónico

Se encuentra implementada y comprobada mediante pruebas
automatizadas la generación de correos ante cambios de estado.

Queda pendiente verificar su recepción efectiva mediante
la configuración SMTP general.

### 25.5. Coordinación de responsabilidades

La implementación de la HU02 corresponde a otra integrante
del equipo, de acuerdo con la distribución de responsabilidades.

La revisión independiente y aprobación del PR #121
corresponden a la responsable de integración.

## 26. Conclusión general

Se implementaron y validaron las principales funcionalidades
del módulo de solicitudes de atención de la Fundación
Sangre Verde.

El trabajo comprendió el registro de solicitudes, la gestión
de beneficiarios, la protección de documentos, la revisión
administrativa, la asignación de profesionales, la generación
de comprobantes y la comunicación de cambios de estado.

Asimismo, se comprobó la compatibilidad con el módulo
profesional de disponibilidad y reserva de horas.

La última ejecución local finalizó con 195 pruebas
automatizadas aprobadas de un total de 195 ejecutadas.

Se mantienen identificadas las validaciones que requieren
confirmación del cliente, configuración del entorno
o coordinación con otros integrantes del equipo.

Pull Request asociado:
[PR #121 – Implementación y validación final del módulo de solicitudes](https://github.com/sofia201205/fundacion-sangre-verde/pull/121)

## 27. Prevención de beneficiarios duplicados – 14/12/2026

### 27.1. Objetivo

Prevenir la creación de beneficiarios familiares duplicados
ante solicitudes simultáneas realizadas por un mismo titular,
permitiendo que distintos titulares puedan registrar al
mismo hijo.

### 27.2. Verificación de registros existentes

Antes de incorporar la restricción de unicidad se realizó
una consulta de lectura sobre la base de datos local.

| Indicador | Resultado |
|---|---:|
| Beneficiarios registrados | 3 |
| Familiares | 2 |
| Funcionarios | 1 |
| Registros sin titular asociado | 1 |
| Grupos duplicados por titular y RUT normalizado | 0 |
| Registros excedentes | 0 |

![Verificación de beneficiarios](95_verificacion_beneficiarios_antes_restriccion.png)

### 27.3. Implementación de la restricción

Se incorporó una restricción UniqueConstraint en el modelo
Beneficiario, utilizando conjuntamente los campos
funcionario_titular y rut.

La restricción se aplica a los registros que cuentan con
un funcionario titular asociado.

Se mantiene la normalización del RUT realizada por el
formulario y la reutilización de beneficiarios mediante
get_or_create.

La implementación permite que distintos titulares registren
al mismo hijo, conservando sus respectivos vínculos.

![Simulación de migración](96_simulacion_migracion_unicidad_beneficiario.png)

### 27.4. Migración y protección de registros existentes

Se incorporó la siguiente migración:

0016_beneficiario_uniq_beneficiario_titular_rut.py

Antes de crear la restricción, la migración comprueba
los registros existentes asociados a un titular para
detectar duplicados y formatos inconsistentes de RUT.

Si existen incompatibilidades, la migración se detiene
para permitir su revisión, sin eliminar automáticamente
beneficiarios ni solicitudes relacionadas.

En el entorno local la migración se aplicó correctamente.

![Plan de migración](97_verificacion_plan_migracion_unicidad.png)

![Migración aplicada](98_migracion_unicidad_beneficiario_aplicada.png)

### 27.5. Pruebas automatizadas de unicidad y concurrencia

Se incorporaron seis pruebas automatizadas específicas.

| Validación | Resultado |
|---|---|
| Bloqueo de duplicados del mismo titular y RUT | Aprobada |
| Registro del mismo hijo por distintos titulares | Aprobada |
| Registro de distintos hijos por un mismo titular | Aprobada |
| Reutilización de beneficiarios existentes | Aprobada |
| Conservación de los datos originales | Aprobada |
| Prevención de duplicados ante solicitudes simultáneas | Aprobada |

La prueba de concurrencia utilizó dos conexiones independientes
a PostgreSQL para simular operaciones simultáneas.

Se comprobó la creación de dos solicitudes vinculadas
a un único registro de beneficiario.

Resultado: 6 de 6 pruebas aprobadas.

![Pruebas de unicidad](99_pruebas_unicidad_concurrencia_beneficiarios.png)

### 27.6. Pruebas generales posteriores a la corrección

| Indicador | Resultado |
|---|---:|
| Pruebas anteriores | 195 |
| Nuevas pruebas | 6 |
| Total ejecutadas | 201 |
| Pruebas aprobadas | 201 |
| Fallos | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 127,542 segundos |

![Pruebas generales](100_pruebas_generales_201_aprobadas.png)

### 27.7. Conclusión

Se implementó la prevención de duplicados por titular y RUT
almacenado en la base de datos, manteniendo la posibilidad
de registrar un mismo familiar bajo distintos titulares.

La migración se aplicó satisfactoriamente en el entorno local
y las 201 pruebas automatizadas finalizaron sin fallos.

Estos resultados actualizan los resultados generales
documentados en las secciones anteriores.

Queda pendiente la revisión independiente de la corrección
en el entorno de integración.

## 28. Unicidad de beneficiarios titulares y normalización del RUT – 15/12/2026

### 28.1. Objetivo

Atender las observaciones realizadas durante la revisión
independiente del Pull Request #121, relacionadas con la
prevención de beneficiarios titulares duplicados y la
normalización del RUT desde el administrador de Django.

La revisión independiente anterior confirmó la aprobación
de las 201 pruebas automatizadas y tres comprobaciones
adicionales de privacidad del comprobante de solicitud HU03.

### 28.2. Diagnóstico previo de registros existentes

Antes de incorporar una nueva restricción se realizó una
consulta de los beneficiarios existentes en el entorno
local aislado de pruebas.

| Indicador | Resultado |
|---|---:|
| Beneficiarios registrados | 3 |
| Beneficiarios titulares | 1 |
| Beneficiarios familiares | 2 |
| Registros sin vinculación | 0 |
| Grupos duplicados de titulares | 0 |
| Grupos duplicados de familiares | 0 |
| RUT con formato diferente | 0 |
| RUT vacíos | 0 |

No se detectaron duplicados ni inconsistencias de formato
en los registros consultados.

![Diagnóstico de beneficiarios](102_diagnostico_beneficiarios_titulares_rut.png)

### 28.3. Implementación de la restricción de unicidad

Se incorporó una restricción de unicidad condicional
sobre los campos usuario y RUT del modelo Beneficiario.

La restricción se aplica a los registros que poseen
un usuario asociado.

Se conservó la restricción anterior correspondiente
a los beneficiarios familiares, permitiendo que distintos
titulares puedan registrar al mismo familiar.

La implementación mantiene la reutilización de registros
existentes mediante get_or_create y refuerza la protección
frente a solicitudes simultáneas.

### 28.4. Normalización y validación del RUT

Se incorporó el archivo validadores.py para centralizar
la normalización del RUT de los beneficiarios.

La función compartida se utiliza en el formulario de
solicitudes y en el administrador de beneficiarios
de Django.

Se incorporaron las siguientes validaciones:

- Eliminación de puntos, espacios y guiones.
- Conversión del dígito verificador K a mayúscula.
- Validación de la longitud del RUT.
- Validación de caracteres permitidos.
- Comprobación del dígito verificador mediante módulo 11.
- Almacenamiento en formato normalizado con guion.
- Prevención de duplicados por diferencias de formato
  desde los formularios indicados.

### 28.5. Migración y protección de registros existentes

Se incorporó la migración:

0017_beneficiario_uniq_beneficiario_usuario_rut.py

La migración realiza una comprobación preventiva de
duplicados y formatos inconsistentes antes de crear
la nueva restricción.

En caso de encontrar incompatibilidades, la operación
se detiene para permitir su revisión manual.

La migración no elimina ni modifica automáticamente
los registros existentes.

Durante la comprobación en PostgreSQL se utiliza un
bloqueo de tabla para evitar escrituras concurrentes.

Se conservaron las migraciones anteriores, incluyendo
la 0008, 0015 y 0016.

![Simulación de migración](103_simulacion_migracion_unicidad_titulares.png)

![Verificación del plan de migración](104_verificacion_plan_migracion_titulares.png)

![Migración 0017 aplicada](105_migracion_unicidad_titulares_aplicada.png)

### 28.6. Pruebas automatizadas de titulares y RUT

Se incorporaron 16 pruebas automatizadas adicionales.

| Validación | Cantidad | Resultado |
|---|---:|---|
| Unicidad y conservación de titulares | 3 | Aprobadas |
| Normalización y validación del RUT | 7 | Aprobadas |
| Administrador de Django | 4 | Aprobadas |
| Protección de registros ante conflictos | 1 | Aprobada |
| Concurrencia de titulares | 1 | Aprobada |
| **Total** | **16** | **Aprobadas** |

La prueba de concurrencia utilizó dos conexiones
independientes a PostgreSQL y verificó la creación
de dos solicitudes asociadas a un único beneficiario.

![Pruebas de titulares y RUT](106_pruebas_titulares_normalizacion_rut_16_aprobadas.png)

### 28.7. Resultado general posterior a la corrección

| Indicador | Resultado |
|---|---:|
| Pruebas anteriores | 201 |
| Pruebas nuevas | 16 |
| Total ejecutadas | 217 |
| Pruebas aprobadas | 217 |
| Fallos | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 128,040 segundos |

![217 pruebas aprobadas](107_pruebas_generales_217_aprobadas.png)


## 29. Validación de requerimientos con el cliente – 15/12/2026

### 29.1. Confirmación de las áreas oficiales

Mediante la coordinación realizada por Belén con el
representante de Fundación Sangre Verde se confirmaron
las cuatro áreas oficiales de atención.

- Psicología.
- Jurídica.
- Psicopedagogía.
- Social.

### 29.2. Confirmación del funcionamiento de áreas congeladas

El representante de la Fundación confirmó los siguientes
requerimientos:

- El administrador debe poder activar y desactivar
  manualmente las áreas de atención.
- Las áreas desactivadas no deben aparecer disponibles
  para ingresar nuevas solicitudes.
- Las solicitudes registradas anteriormente deben
  conservarse.
- Las horas previamente agendadas deben mantenerse.
- Los registros anteriores deben poder gestionarse
  normalmente durante la desactivación.
- Las áreas deben poder reactivarse cuando vuelvan
  a estar operativas.

Esta confirmación actualiza el criterio funcional
documentado anteriormente para las áreas sin
profesionales disponibles.

![Confirmación de requerimientos del cliente](101_confirmacion_cliente_areas_atencion.png)


## 30. Implementación de la gestión de áreas de atención – 15/12/2026

### 30.1. Diagnóstico inicial

Se revisó el modelo AreaAtencion, su configuración en
el administrador de Django y los filtros utilizados
en los formularios y vistas de solicitudes.

Se identificó la existencia del campo estado_area,
que permite representar el estado activo o inactivo
de cada área.

El diagnóstico inicial del entorno local presentó
los siguientes resultados:

| Área | Estado | Profesionales activos | Solicitudes |
|---|---|---:|---:|
| Psicología | Activa | 1 | 6 |
| Área de prueba | Activa | 0 | 2 |
| **Total** | | **1** | **8** |

![Diagnóstico de áreas](108_diagnostico_areas_atencion_existentes.png)

![Solicitudes existentes](109_verificacion_solicitudes_areas_existentes.png)

![Diagnóstico de profesionales](111_diagnostico_profesionales_areas.png)

### 30.2. Administración manual de áreas

Se configuró el administrador de Django para facilitar
la gestión de las áreas de atención.

Las funcionalidades incorporadas permiten:

- Visualizar el nombre y estado de cada área.
- Modificar el estado desde el listado administrativo.
- Filtrar áreas activas e inactivas.
- Buscar áreas por nombre.
- Ordenar las áreas alfabéticamente.

Se reutilizó el campo estado_area existente, sin
incorporar modificaciones adicionales a la estructura
del modelo.

La activación y desactivación se realiza manualmente
por personal con permisos administrativos suficientes.

![Validación del administrador](110_validacion_administracion_areas.png)

### 30.3. Configuración de áreas oficiales

Se implementó el comando de administración:

configurar_areas_oficiales

Este comando permite:

- Simular los cambios antes de aplicarlos.
- Crear las áreas oficiales faltantes.
- Conservar la configuración de las áreas existentes.
- Reconocer diferencias de mayúsculas y tildes.
- Detectar posibles áreas duplicadas.
- Crear nuevas áreas inicialmente inactivas.
- Desactivar opcionalmente el área de prueba.
- Conservar los registros y relaciones existentes.

La creación inicial de áreas inactivas corresponde
a una decisión preventiva de configuración mientras
se habilitan los profesionales correspondientes.

![Simulación de configuración](112_simulacion_configuracion_areas_oficiales.png)

### 30.4. Resultado de la configuración local

| Área | Estado | Solicitudes conservadas |
|---|---|---:|
| Psicología | Activa | 6 |
| Jurídica | Inactiva | 0 |
| Psicopedagogía | Inactiva | 0 |
| Social | Inactiva | 0 |
| Área de prueba | Inactiva | 2 |
| **Total** | | **8** |

Se conservaron las ocho solicitudes existentes.

El área de prueba fue desactivada, manteniendo sus
dos solicitudes anteriores.

Se realizó una segunda simulación para comprobar que
las áreas configuradas fueran reconocidas sin proponer
la creación de nuevos duplicados.

![Configuración de áreas oficiales](113_configuracion_areas_oficiales_conservacion_solicitudes.png)

### 30.5. Conservación de solicitudes y atenciones anteriores

Se ajustaron los filtros utilizados en la asignación
de profesionales para permitir la gestión de solicitudes
aprobadas anteriormente al congelamiento de un área.

Se mantuvieron los controles correspondientes a:

- Profesional activo.
- Cuenta de usuario habilitada.
- Profesional perteneciente al área de la solicitud.
- Solicitud aprobada.
- Permisos de acceso del coordinador.

Se conservó el filtro de áreas activas para el ingreso
de nuevas solicitudes.

### 30.6. Pruebas automatizadas de configuración de áreas

Se incorporaron 16 pruebas automatizadas para comprobar
la configuración, activación, desactivación, reactivación,
selección y conservación de registros.

Resultado: 16 de 16 pruebas aprobadas.

![Pruebas de áreas de atención](114_pruebas_areas_atencion_16_aprobadas.png)

### 30.7. Pruebas de gestión de áreas congeladas

Se incorporaron 10 pruebas automatizadas adicionales.

| Validación | Resultado |
|---|---|
| Conservación del vínculo con la solicitud anterior | Aprobada |
| Conservación de horas agendadas | Aprobada |
| Reserva de solicitudes anteriores asignadas | Aprobada |
| Bloqueo de reservas sin asignación | Aprobada |
| Reactivación sin pérdida de citas | Aprobada |
| Visualización de citas por coordinador | Aprobada |
| Acceso al detalle anterior | Aprobada |
| Restricción entre coordinadores de distintas áreas | Aprobada |
| Confirmación de atenciones anteriores | Aprobada |
| Bloqueo de confirmaciones futuras | Aprobada |

Resultado: 10 de 10 pruebas aprobadas.

![Pruebas de áreas congeladas](115_pruebas_gestion_areas_congeladas_10_aprobadas.png)

### 30.8. Pruebas de asignación profesional

Se incorporaron cuatro pruebas automatizadas para
comprobar la asignación de profesionales después de
desactivar un área.

| Validación | Resultado |
|---|---|
| Asignación a una solicitud anterior | Aprobada |
| Rechazo de profesional inactivo | Aprobada |
| Rechazo de profesional de otra área | Aprobada |
| Rechazo de profesional con cuenta inactiva | Aprobada |

Resultado: 4 de 4 pruebas aprobadas.

![Pruebas de asignación profesional](116_pruebas_asignacion_area_congelada_4_aprobadas.png)


## 31. Consolidación final de pruebas automatizadas – 15/12/2026

### 31.1. Entorno de ejecución

Las pruebas se ejecutaron mediante Docker Compose
en el entorno local aislado pruebas-paula, utilizando
Django y PostgreSQL.

Se utilizó el siguiente comando:

    docker compose -p pruebas-paula run --rm --no-deps maintenance python manage.py test

### 31.2. Resultados consolidados

| Conjunto de pruebas | Cantidad |
|---|---:|
| Pruebas anteriores | 201 |
| Unicidad de titulares y normalización del RUT | 16 |
| Configuración de áreas oficiales | 16 |
| Gestión de áreas congeladas | 10 |
| Asignación profesional en áreas congeladas | 4 |
| **Total** | **247** |

| Indicador | Resultado |
|---|---:|
| Pruebas incorporadas durante la jornada | 46 |
| Pruebas ejecutadas | 247 |
| Pruebas aprobadas | 247 |
| Fallos | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 141,535 segundos |

![247 pruebas generales aprobadas](117_pruebas_generales_247_aprobadas.png)

### 31.3. Conclusión

Se completaron las correcciones relacionadas con la
unicidad de beneficiarios titulares, la normalización
del RUT y la protección de registros existentes.

También se implementó la administración manual de las
áreas de atención conforme a los requerimientos
confirmados por el cliente.

Se comprobó la conservación de las solicitudes anteriores,
la gestión de atenciones previamente registradas y el
mantenimiento de las restricciones de acceso evaluadas.

La suite automatizada del proyecto finalizó con
247 pruebas aprobadas en el entorno local.

Estos resultados actualizan los resultados generales
documentados en las secciones anteriores.

### 31.4. Consideraciones para la integración

- Aplicar la migración 0017 después de revisar los
  registros existentes en el entorno correspondiente.
- Ejecutar inicialmente el comando de configuración
  de áreas oficiales en modo simulación.
- Revisar las áreas y sus estados antes de aplicar cambios.
- Habilitar manualmente las áreas cuando se encuentren
  operativas.
- Conservar las solicitudes y atenciones anteriores.
- Realizar una revisión independiente de los cambios
  incorporados al Pull Request #121.
- Ejecutar nuevamente las pruebas después de la integración
  con la rama principal.

## 32. Corrección de duplicidad de titulares por formato de RUT – 15/12/2026

### 32.1. Observación de la revisión independiente

Durante la revisión independiente del commit c9df103,
se comprobó que la migración 0017 y las 250 pruebas
ejecutadas por la revisora finalizaron correctamente.

Sin embargo, una prueba adicional de integración
permitió detectar la generación de beneficiarios
titulares duplicados cuando el RUT del usuario
contenía puntos y el beneficiario existente tenía
el RUT normalizado.

La diferencia de formato provocaba que ambos valores
fueran considerados distintos durante la búsqueda
del beneficiario.

### 32.2. Corrección implementada

Se modificó el archivo `applications/solicitudes/views.py`
incorporando la función compartida `_obtener_titular()`.

La corrección se aplicó en los siguientes procesos:

- Creación de nuevas solicitudes de atención.
- Asignación de solicitudes aprobadas a profesionales.

La implementación permite:

- Normalizar y validar el RUT del solicitante.
- Buscar beneficiarios existentes del mismo usuario.
- Reconocer formatos históricos equivalentes del RUT.
- Reutilizar el beneficiario existente.
- Conservar los datos originales del beneficiario.
- Evitar la reutilización de beneficiarios de otros usuarios.
- Crear nuevos titulares con el RUT normalizado cuando corresponda.

Se mantuvieron las restricciones de unicidad existentes
y la utilización de `get_or_create`.

La corrección no requirió modificar la migración 0017
ni eliminar registros históricos.

### 32.3. Pruebas automatizadas de integración

Se incorporó el archivo:

`applications/solicitudes/tests_integracion_rut.py`

También se actualizó una prueba existente en
`applications/solicitudes/tests.py` para comprobar
el almacenamiento del RUT normalizado.

Se ejecutaron cinco nuevas pruebas de integración.

| Validación | Resultado |
|---|---|
| Asignación reutiliza titular histórico con puntos | Aprobada |
| Asignación reutiliza titular normalizado | Aprobada |
| Creación impide reutilizar el titular de otro usuario | Aprobada |
| Creación reutiliza titular histórico con puntos | Aprobada |
| Creación reutiliza titular normalizado | Aprobada |

Las pruebas comprobaron la reutilización del identificador
original del beneficiario y la conservación de sus datos
en los escenarios evaluados.

| Indicador | Resultado |
|---|---|
| Pruebas ejecutadas | 5 |
| Pruebas aprobadas | 5 |
| Fallos | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 3,775 segundos |

![Pruebas de integración del RUT de titulares](118_pruebas_integracion_rut_titulares_5_aprobadas.png)

### 32.4. Ejecución de pruebas generales

Posteriormente se ejecutó la suite automatizada completa
disponible en la rama local `fix/solicitudes-finales`,
mediante Docker Compose, Django y PostgreSQL.

Se utilizó el entorno aislado `pruebas-paula`.

    docker compose -p pruebas-paula run --rm --no-deps maintenance python manage.py test

| Conjunto de pruebas | Cantidad |
|---|---:|
| Pruebas anteriores | 201 |
| Unicidad de titulares y normalización del RUT | 16 |
| Configuración de áreas oficiales | 16 |
| Gestión de áreas congeladas | 10 |
| Asignación profesional en áreas congeladas | 4 |
| Integración y reutilización de titulares por RUT | 5 |
| **Total** | **252** |

| Indicador | Resultado |
|---|---:|
| Pruebas adicionales respecto de las 201 anteriores | 51 |
| Pruebas ejecutadas | 252 |
| Pruebas aprobadas | 252 |
| Fallos | 0 |
| Errores | 0 |
| Porcentaje de aprobación | 100 % |
| Tiempo de ejecución | 143,572 segundos |

![252 pruebas generales aprobadas](119_pruebas_generales_252_aprobadas.png)

### 32.5. Conclusión

Se corrigió la duplicidad de beneficiarios titulares
originada por diferencias en el formato del RUT,
tanto en la creación de solicitudes como en la
asignación profesional.

Se comprobó la reutilización de beneficiarios existentes,
la conservación de registros históricos y la separación
de beneficiarios pertenecientes a distintos usuarios.

Las cinco nuevas pruebas de integración y las 252
pruebas generales finalizaron satisfactoriamente
en el entorno local.

Estos resultados actualizan los resultados generales
documentados en las secciones anteriores.

### 32.6. Pendientes de integración

- Nueva revisión independiente de la corrección.
- Validación conjunta con las pruebas de privacidad.
- Integración de los cambios aprobados mediante el PR #121.
- Ejecución de pruebas generales posteriores a la integración.
- Cierre de las tareas completamente validadas conforme
  a las indicaciones de la coordinación del proyecto.
## 33. Revisión documental del [PR #135](https://github.com/sofia201205/fundacion-sangre-verde/pull/135)

**16 de diciembre de 2026 · Paula Orrego**

Revisé las evidencias individuales de Sofía y aprobé la primera versión. Cuando se incorporaron las secciones 9 a 13, revisé la documentación de la integración del PR #134, la limpieza de respaldos del PR #118, los requisitos de registro, el apoyo con migraciones y la coordinación con la Fundación. Dejé la revisión técnica del registro en el PR #141.

**Revisión inicial y complementaria** · [120](120_revision_aprobacion_PR135_sofia.png) · [133](133_revision_complementaria_PR135_sofia.png)

## 34. Ensayo de regularización de RUT ficticios

Restauré un respaldo local en PostgreSQL 16. La copia ya tenía aplicadas las migraciones 0016 y 0017. Por eso preparé otra base aislada hasta 0015 para reproducir el problema sin revertir migraciones ni intervenir la base original.

| Etapa | Resultado | Capturas |
|---|---|---|
| Respaldo inicial | Los conteos de la copia coincidieron con el origen. | [121](121_respaldo_preventivo_restauracion_aislada.png) · [122](122_diagnostico_inicial_base_aislada.png) · [123](123_verificacion_migraciones_base_aislada.png) |
| Preparación | Creé la base controlada y apliqué las migraciones hasta 0015. | [124](124_creacion_base_prueba_controlada.png) · [125](125_preparacion_base_aislada_hasta_0015.png) |
| Diagnóstico y respaldo | Los verificadores detectaron 10 inconsistencias para 0016 y 8 para 0017, con casos compartidos y sin duplicados. Restauré el respaldo de la muestra antes de corregirla. | [126](126_diagnostico_rut_ficticios_antes.png) · [127](127_respaldo_verificado_muestra_ficticia.png) |
| Revisión individual | Contrasté los 11 casos con referencias ficticias predefinidas. Diez tenían diferencias en el dígito verificador y uno solo requería ajustar el formato. | [128](128_revision_individual_rut_ficticios.png) · [129](129_verificacion_manual_digitos_rut.png) |
| Reversión y confirmación | Probé la reversión con ROLLBACK y después confirmé las 11 correcciones en la base controlada. | [130](130_simulacion_regularizacion_rut_rollback.png) · [131](131_regularizacion_rut_confirmada.png) |
| Migraciones | Apliqué 0016 y 0017 y verifiqué ambas restricciones de unicidad. Se conservaron los conteos de 11 usuarios, 11 beneficiarios y 11 solicitudes. | [132](132_migraciones_0016_0017_verificadas.png) |

Compartí el [procedimiento y los resultados del ensayo](Ensayo_RUT_0016_0017.md) con Javiera para apoyar las pruebas cruzadas de HU04. Cada entorno requiere respaldo propio y revisión de sus registros. Esta evidencia corresponde únicamente al ensayo controlado.

## 35. Documentos obligatorios en solicitudes de atención

Implementé el [issue #137](https://github.com/sofia201205/fundacion-sangre-verde/issues/137) en el [PR #142](https://github.com/sofia201205/fundacion-sangre-verde/pull/142), commit [7a22464](https://github.com/sofia201205/fundacion-sangre-verde/commit/7a22464). Agregué campos independientes para la TICAR y la cédula de identidad, con instrucciones y mensajes de error. Se admiten hasta tres archivos adicionales, con un máximo de cinco archivos de 5 MB cada uno en formato JPG, JPEG, PNG o PDF.

Las seis pruebas nuevas cubren la entrega de ambos documentos, la ausencia de cada uno por separado, la ausencia de ambos, el límite total y el rechazo de un PDF inválido. Adapté las pruebas anteriores de creación de solicitudes e integración de RUT.

| Verificación | Resultado | Captura |
|---|---|---|
| Pruebas específicas | 6 de 6 aprobadas | [134](134_pruebas_documentos_obligatorios_issue137.png) |
| Suite de la rama | 261 de 261 aprobadas en 150,602 segundos | [135](135_pruebas_generales_261_aprobadas_issue137.png) |
| Modelos y migraciones | Django no detectó cambios que requirieran generar migraciones. | [136](136_verificacion_migraciones_issue137.png) |
| Publicación | Envié el commit y solicité revisión a Sofía. | [137](137_commit_push_documentos_obligatorios.png) · [138](138_creacion_PR142_documentos_obligatorios.png) |

## 36. Revisión técnica independiente del [PR #141](https://github.com/sofia201205/fundacion-sangre-verde/pull/141)

Revisé el registro público del [issue #138](https://github.com/sofia201205/fundacion-sangre-verde/issues/138) en el commit [c9b3164](https://github.com/sofia201205/fundacion-sangre-verde/commit/c9b3164). Preparé una copia de trabajo independiente con Git worktree, Docker y PostgreSQL 16. Revisé la obligatoriedad de los documentos, la comprobación de extensión, tamaño y firma inicial, el almacenamiento y los permisos de descarga.

| Verificación | Resultado | Captura |
|---|---|---|
| Entorno independiente | Imagen construida desde el commit revisado | [139](139_preparacion_entorno_revision_PR141.png) |
| Pruebas específicas | 6 de 6 aprobadas | [140](140_pruebas_especificas_revision_PR141.png) |
| Suite de la rama | 264 de 264 aprobadas en 146,826 segundos | [141](141_pruebas_generales_264_revision_PR141.png) |
| Comprobación de migraciones | Sin cambios pendientes de generar | [142](142_verificacion_migraciones_PR141.png) |
| Revisión publicada | Sugerí eliminar una importación duplicada y ampliar la validación de integridad de archivos. | [143](143_aprobacion_revision_tecnica_PR141.png) |

Los totales de 261 y 264 corresponden a ramas distintas. Cada total incluye las pruebas específicas de su rama.

## 37. Aprobación y seguimiento del PR #142

Sofía aprobó el cambio y sugirió identificar el tipo de documento en el nombre del archivo para facilitar la revisión del coordinador. Respondí a la observación y quedó registrada como mejora futura. La revisión visual y móvil se coordinó con Stefanía. Al registrar esta evidencia, la integración seguía pendiente.

**Aprobación y respuesta** · [144](144_aprobacion_PR142_sofia.png)
