$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression.FileSystem

$Fecha = Get-Date -Format "yyyyMMdd_HHmmss"
$Carpeta = "backups\respaldo_fsv_$Fecha"
$ArchivoDb = "respaldo_fsv_$Fecha.dump"
$RutaDbLocal = "$Carpeta\$ArchivoDb"
$ArchivoZip = "$Carpeta\archivos_fsv_$Fecha.zip"
$RespaldoOk = $false

New-Item -ItemType Directory -Force -Path $Carpeta | Out-Null

try {
    Write-Host "[1/3] Generando y validando respaldo de PostgreSQL..." -ForegroundColor Yellow
    docker compose exec -T db sh -c "pg_dump -U `$POSTGRES_USER -d `$POSTGRES_DB -F c -f /tmp/$ArchivoDb"
    if ($LASTEXITCODE -ne 0) { throw "Error en pg_dump (Código $LASTEXITCODE)" }

    # Verificar integridad interna del dump antes de extraerlo
    docker compose exec -T db sh -c "pg_restore --list /tmp/$ArchivoDb > /dev/null"
    if ($LASTEXITCODE -ne 0) { throw "El archivo .dump generado está corrupto o ilegible" }

    docker compose cp "db:/tmp/$ArchivoDb" "$RutaDbLocal"
    if ($LASTEXITCODE -ne 0) { throw "Error al copiar el respaldo desde el contenedor db" }

    docker compose exec -T db rm -f "/tmp/$ArchivoDb"
    if ($LASTEXITCODE -ne 0) { throw "Error al limpiar archivo temporal en el contenedor db" }

    if (-not (Test-Path $RutaDbLocal) -or (Get-Item $RutaDbLocal).Length -eq 0) {
        throw "El archivo $ArchivoDb copiado está vacío o no existe."
    }

    Write-Host "[2/3] Respaldando y verificando estructura de media/ y documentos_privados/..." -ForegroundColor Yellow
    $Rutas = @()
    if (Test-Path "media") { $Rutas += "media" }
    if (Test-Path "documentos_privados") { $Rutas += "documentos_privados" }

    if ($Rutas.Count -gt 0) {
        Compress-Archive -Path $Rutas -DestinationPath $ArchivoZip -Force

        # Verificar integridad y estructura de carpetas esperada dentro del .zip
        $ZipVerificacion = [System.IO.Compression.ZipFile]::OpenRead((Resolve-Path $ArchivoZip))
        try {
            $Entradas = $ZipVerificacion.Entries | ForEach-Object { $_.FullName -replace '\\', '/' }
            foreach ($dir in $Rutas) {
                $TieneCarpeta = $Entradas | Where-Object { $_ -like "$dir/*" }
                if (-not $TieneCarpeta) {
                    throw "El archivo comprimido no contiene la estructura de carpeta esperada '$dir/'."
                }
            }
        }
        finally {
            $ZipVerificacion.Dispose()
        }

        Write-Host "Archivos multimedia y privados respaldados y verificados en $ArchivoZip" -ForegroundColor Green
    } else {
        Write-Warning "No se encontraron carpetas media/ ni documentos_privados/ en el directorio local."
    }
    Write-Host "[3/3] Generando y comprobando sumas de verificación SHA-256 (integridad)..." -ForegroundColor Yellow
    $HashDb = (Get-FileHash $RutaDbLocal -Algorithm SHA256).Hash
    $HashDb | Out-File "$RutaDbLocal.sha256" -Encoding ascii
    if ((Get-Content "$RutaDbLocal.sha256").Trim() -ne $HashDb) {
        throw "Error al verificar la suma SHA-256 de $ArchivoDb."
    }

    if (Test-Path $ArchivoZip) {
        $HashZip = (Get-FileHash $ArchivoZip -Algorithm SHA256).Hash
        $HashZip | Out-File "$ArchivoZip.sha256" -Encoding ascii
        if ((Get-Content "$ArchivoZip.sha256").Trim() -ne $HashZip) {
            throw "Error al verificar la suma SHA-256 de $ArchivoZip."
        }
    }

    $RespaldoOk = $true
    Write-Host "Respaldo completo y verificado creado exitosamente en .\$Carpeta" -ForegroundColor Green
}
catch {
    Write-Error "Error detectado durante el respaldo: $_"
    exit 1
}
finally {
    # Punto 4: Garantiza limpieza ante error o interrupción (Ctrl+C)
    if (-not $RespaldoOk) {
        docker compose exec -T db rm -f "/tmp/$ArchivoDb" 2>$null | Out-Null
        if (Test-Path $Carpeta) {
            Remove-Item -Recurse -Force $Carpeta
            Write-Warning "Se eliminó la carpeta incompleta .\$Carpeta para evitar respaldos corruptos."
        }
    }
}
