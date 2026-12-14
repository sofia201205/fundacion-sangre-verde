# Evidencias individuales — Sofía Parra

## 14 de diciembre de 2026 — Bloque de la tarde

Horario de trabajo: 17:45 a 19:15.

## 1. Evidencias de revisión e integración

| Evidencia | Descripción |
|---|---|
| 01_aprobacion_PR120.png | Aprobación de las mejoras del calendario y atenciones. |
| 02_aprobacion_PR123.png | Revisión independiente de las evidencias individuales. |
| 03_integracion_PR123.png | Integración de la documentación en main. |
| 04_revision_PR122.png | Revisión técnica y observaciones de seguridad del procedimiento de respaldo. |
| 05_creacion_PR124.png | Creación del PR de configuración SMTP y solicitud de revisión independiente. |

## 2. Integración del PR #120

- Revisión independiente del commit e106152.
- Ejecución de 171 pruebas automatizadas.
- Resultado: 171 pruebas exitosas.
- Tiempo de ejecución: 145,901 segundos.
- Comprobaciones de Django: 0 problemas.
- Integración aprobada en main.

## 3. Respaldo preventivo y actualización del entorno original

Resultados registrados desde la terminal:

- Archivo de respaldo: respaldo_previo_PR120_20261214_182209.dump.
- Tamaño: 154.384 bytes.
- Catálogo PostgreSQL: 393 entradas.
- Formato CUSTOM y compresión gzip.
- Comparación SHA256 entre la copia local y Docker: True.
- Migración 0013_atencion_confirmacion: OK.
- Migración 0014_atencion_no_realizada: OK.
- Página principal: HTTP 200.

El respaldo se mantiene fuera del repositorio. Se verificó su catálogo y la coincidencia de ambas copias, sin realizar una restauración de este respaldo específico.

## 4. Validación de seguridad

- DEBUG: False.
- ALLOWED_HOSTS: localhost y 127.0.0.1.
- Usuario PostgreSQL: sangre_verde.
- Permisos de superusuario, creación de bases de datos y creación de roles: False.
- Consulta de los nuevos campos de atenciones: OK.

## 5. Configuración de correo SMTP — PR #124

Commit: 351aba2.

| Prueba | Resultado |
|---|---|
| Modo consola | Correcto |
| SMTP STARTTLS, puerto 587 | Correcto |
| SMTP SSL, puerto 465 | Correcto |
| Rechazo de configuración incompleta | Correcto |
| Validación Docker Compose | Sin errores |
| Django system check | 0 problemas |

Las pruebas utilizaron credenciales ficticias y no realizaron envíos reales.

## 6. Gestión y coordinación del equipo

- Coordinación con Paula para integrar solicitudes y migraciones.
- Revisión de los scripts de respaldo de Mariana y solicitud de correcciones.
- Validación del cliente sobre la responsabilidad de avisar al solicitante ante cancelaciones o modificaciones de citas.
- Comunicación de la regla de negocio validada al equipo correspondiente.
- Solicitud de revisión independiente del PR #124.

## 7. Pendientes

- Integración y revisión del PR #121.
- Correcciones y validación del PR #122.
- Revisión independiente y pruebas de regresión del PR #124.
- Envío real de correos con credenciales institucionales autorizadas.
- Validación de recuperación de contraseña de extremo a extremo.

## 8. Criterios de evaluación relacionados

A2, A3, A4, A5, A6, A7, A8 y A9.

Las comprobaciones de terminal se documentan mediante transcripciones de los resultados obtenidos durante el bloque. No se incluyen conversaciones privadas, credenciales ni respaldos con información de la base de datos.