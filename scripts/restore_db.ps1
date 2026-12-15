param(
    [Parameter(Mandatory=$true)]
    [string]$CarpetaRespaldo,

    [Parameter(Mandatory=$false)]
    [string]$BdDestino = ""
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $CarpetaRespaldo)) {
    Write-Error "No existe la carpeta de respaldo: $CarpetaRespaldo"
    exit 1
}

$DumpFile = Get-ChildItem -Path $CarpetaRespaldo -Filter "*.dump" | Select-Object -First 1
$ZipFile  = Get-ChildItem -Path $CarpetaRespaldo -Filter "*.zip"  | Select-Object -First 1

if (-not $DumpFile) {
    Write-Error "No se encontro ningun archivo .dump dentro de $CarpetaRespaldo"
    exit 1
}

Write-Host "=================================================================" -ForegroundColor Red
Write-Host " ADVERTENCIA DE SEGURIDAD: RESTAURACION CON --clean" -ForegroundColor Red
Write-Host "=================================================================" -ForegroundColor Red
Write-Host "Esta accion sobrescribira los datos existentes en la base de datos." -ForegroundColor Yellow
Write-Host "Origen : $CarpetaRespaldo"
if ($BdDestino -ne "") { Write-Host "Destino (BD aislada): $BdDestino" -ForegroundColor Cyan }

$Confirm = Read-Host "Escriba CONFIRMAR para continuar"
if ($Confirm -ne "CONFIRMAR") {
    Write-Host "Restauracion cancelada por el usuario." -ForegroundColor Cyan
    exit 0
}

Write-Host "`n[1/4] Deteniendo servicio web..." -ForegroundColor Yellow
docker compose stop web

try {
    Write-Host "[2/4] Generando respaldo preventivo previo a la restauracion..." -ForegroundColor Yellow
    $PrevFecha = Get-Date -Format "yyyyMMdd_HHmmss"
    $PrevDir = "backups\preventivo_$PrevFecha"
    New-Item -ItemType Directory -Force -Path $PrevDir | Out-Null

    if ($BdDestino -ne "") {
        docker compose exec -T db sh -c "pg_dump -U `$POSTGRES_USER -d '$BdDestino' -F c -f /tmp/prev_fsv.dump"
    } else {
        docker compose exec -T db sh -c "pg_dump -U `$POSTGRES_USER -d `$POSTGRES_DB -F c -f /tmp/prev_fsv.dump"
    }
    if ($LASTEXITCODE -ne 0) { throw "Error al generar respaldo preventivo de BD (Código $LASTEXITCODE)" }

    docker compose cp "db:/tmp/prev_fsv.dump" "$PrevDir\prev_fsv.dump"
    docker compose exec -T db rm -f /tmp/prev_fsv.dump

    if (Test-Path "media") { Copy-Item -Path "media" -Destination "$PrevDir\media" -Recurse -Force }
    if (Test-Path "documentos_privados") { Copy-Item -Path "documentos_privados" -Destination "$PrevDir\documentos_privados" -Recurse -Force }
    Write-Host "Respaldo preventivo guardado en $PrevDir" -ForegroundColor Green

    Write-Host "[3/4] Restaurando base de datos (--exit-on-error --single-transaction)..." -ForegroundColor Yellow
    docker compose cp $DumpFile.FullName "db:/tmp/restore_fsv.dump"

    if ($BdDestino -ne "") {
        docker compose exec -T db sh -c "pg_restore -U `$POSTGRES_USER -d '$BdDestino' --clean --if-exists --no-owner --exit-on-error --single-transaction /tmp/restore_fsv.dump"
    } else {
        docker compose exec -T db sh -c "pg_restore -U `$POSTGRES_USER -d `$POSTGRES_DB --clean --if-exists --no-owner --exit-on-error --single-transaction /tmp/restore_fsv.dump"
    }
    $RestoreExit = $LASTEXITCODE
    docker compose exec -T db rm -f /tmp/restore_fsv.dump

    if ($RestoreExit -ne 0) {
        Write-Error "Fallo en pg_restore (Codigo $RestoreExit). Transaccion revertida. Respaldo preventivo en $PrevDir"
        exit $RestoreExit
    }

    Write-Host "[4/4] Restaurando carpetas media/ y documentos_privados/..." -ForegroundColor Yellow
    if ($ZipFile) {
        if (Test-Path "media") { Remove-Item -Path "media" -Recurse -Force }
        if (Test-Path "documentos_privados") { Remove-Item -Path "documentos_privados" -Recurse -Force }
        Expand-Archive -Path $ZipFile.FullName -DestinationPath "." -Force
        Write-Host "Carpetas media/ y documentos_privados/ restauradas correctamente." -ForegroundColor Green
    }

    Write-Host "Restauracion completada exitosamente (codigo de salida 0)." -ForegroundColor Green
}
finally {
    Write-Host "Iniciando servicio web nuevamente..." -ForegroundColor Yellow
    docker compose start web
}

