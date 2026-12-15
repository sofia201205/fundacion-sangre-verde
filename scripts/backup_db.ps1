$ErrorActionPreference = "Stop"

$Fecha = Get-Date -Format "yyyyMMdd_HHmmss"
$Carpeta = "backups\respaldo_fsv_$Fecha"
$ArchivoDb = "respaldo_fsv_$Fecha.dump"
$ArchivoZip = "$Carpeta\archivos_fsv_$Fecha.zip"

New-Item -ItemType Directory -Force -Path $Carpeta | Out-Null

Write-Host "[1/3] Generando respaldo de PostgreSQL..." -ForegroundColor Yellow
docker compose exec -T db sh -c "pg_dump -U `$POSTGRES_USER -d `$POSTGRES_DB -F c -f /tmp/$ArchivoDb"
if ($LASTEXITCODE -ne 0) { throw "Error en pg_dump (Código $LASTEXITCODE)" }

# Verificar integridad interna del dump antes de extraerlo
docker compose exec -T db sh -c "pg_restore --list /tmp/$ArchivoDb > /dev/null"
if ($LASTEXITCODE -ne 0) { throw "El archivo .dump generado está corrupto o ilegible" }

docker compose cp "db:/tmp/$ArchivoDb" "$Carpeta\$ArchivoDb"
if ($LASTEXITCODE -ne 0) { throw "Error al copiar el respaldo desde el contenedor db" }

docker compose exec -T db rm -f "/tmp/$ArchivoDb"
if ($LASTEXITCODE -ne 0) { throw "Error al limpiar archivo temporal en el contenedor db" }

Write-Host "[2/3] Respaldando carpetas media/ y documentos_privados/..." -ForegroundColor Yellow
$Rutas = @()
if (Test-Path "media") { $Rutas += "media" }
if (Test-Path "documentos_privados") { $Rutas += "documentos_privados" }

if ($Rutas.Count -gt 0) {
    Compress-Archive -Path $Rutas -DestinationPath $ArchivoZip -Force
    Write-Host "Archivos multimedia y privados respaldados en $ArchivoZip" -ForegroundColor Green
} else {
    Write-Warning "No se encontraron carpetas media/ ni documentos_privados/ en el directorio local."
}

Write-Host "[3/3] Generando sumas de verificación SHA-256 (integridad)..." -ForegroundColor Yellow
(Get-FileHash "$Carpeta\$ArchivoDb" -Algorithm SHA256).Hash | Out-File "$Carpeta\$ArchivoDb.sha256" -Encoding ascii
if (Test-Path $ArchivoZip) {
    (Get-FileHash $ArchivoZip -Algorithm SHA256).Hash | Out-File "$ArchivoZip.sha256" -Encoding ascii
}

Write-Host "Respaldo completo y verificado creado exitosamente en .\$Carpeta" -ForegroundColor Green
