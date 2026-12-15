param(
    [Parameter(Mandatory=$true)]
    [string]$CarpetaRespaldo,

    [Parameter(Mandatory=$false)]
    [string]$BdAlternativa = ""
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $CarpetaRespaldo)) {
    throw "No existe la carpeta de respaldo: $CarpetaRespaldo"
}

$DumpFile = Get-ChildItem -Path $CarpetaRespaldo -Filter "*.dump" | Select-Object -First 1
$ZipFile  = Get-ChildItem -Path $CarpetaRespaldo -Filter "*.zip"  | Select-Object -First 1

if (-not $DumpFile) { throw "No se encontró archivo .dump en $CarpetaRespaldo" }

# 1. VERIFICACIÓN DE INTEGRIDAD (SHA-256)
Write-Host "[1/5] Verificando integridad de los respaldos..." -ForegroundColor Yellow
$DumpHashFile = "$($DumpFile.FullName).sha256"
if (-not (Test-Path $DumpHashFile)) { throw "Falta archivo de integridad: $DumpHashFile" }
if ((Get-Content $DumpHashFile).Trim() -ne (Get-FileHash $DumpFile.FullName -Algorithm SHA256).Hash) {
    throw "ERROR DE INTEGRIDAD: El hash SHA-256 de $($DumpFile.Name) no coincide."
}

if ($ZipFile) {
    $ZipHashFile = "$($ZipFile.FullName).sha256"
    if (-not (Test-Path $ZipHashFile)) { throw "Falta archivo de integridad: $ZipHashFile" }
    if ((Get-Content $ZipHashFile).Trim() -ne (Get-FileHash $ZipFile.FullName -Algorithm SHA256).Hash) {
        throw "ERROR DE INTEGRIDAD: El hash SHA-256 de $($ZipFile.Name) no coincide."
    }
}

# 2. EXTRAER Y VALIDAR EN CARPETA TEMPORAL ANTES DE BORRAR NADA
Write-Host "[2/5] Extrayendo y validando archivos en carpeta temporal..." -ForegroundColor Yellow
$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("fsv_restore_" + [System.Guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $TmpDir | Out-Null

try {
    if ($ZipFile) {
        Expand-Archive -Path $ZipFile.FullName -DestinationPath $TmpDir -Force
        # Validar que el contenido extraído no esté vacío
        $ArchivosExtraidos = Get-ChildItem -Path $TmpDir -Recurse -File
        if ($ArchivosExtraidos.Count -eq 0) {
            throw "El archivo ZIP está vacío tras la extracción; se cancela la operación para evitar pérdida de datos."
        }
    }

    # Validar estructura del .dump dentro del contenedor antes de tocar la BD
    docker compose cp $DumpFile.FullName "db:/tmp/$($DumpFile.Name)"
    if ($LASTEXITCODE -ne 0) { throw "Error al copiar .dump al contenedor db" }

    docker compose exec -T db sh -c "pg_restore --list /tmp/$($DumpFile.Name) > /dev/null"
    if ($LASTEXITCODE -ne 0) { throw "El archivo .dump está dañado; se aborta la restauración." }

    # 3. EVIDENCIA ANTES DE LA RESTAURACIÓN
    Write-Host "[3/5] Registrando evidencia ANTES de la restauración..." -ForegroundColor Cyan
    $AntesFiles = Get-ChildItem -Path "media", "documentos_privados" -Recurse -File -ErrorAction SilentlyContinue
    Write-Host " -> Archivos actuales en entorno principal: $($AntesFiles.Count)"
    $AntesFiles | Select-Object FullName, Length | Format-Table -AutoSize

    # 4. RESTAURACIÓN (AISLADA EN BD ALTERNATIVA vs ENTORNO PRINCIPAL)
    if ($BdAlternativa -ne "") {
        Write-Host "[4/5] Ejecutando restauración aislada en BD alternativa: $BdAlternativa..." -ForegroundColor Yellow
        docker compose exec -T db sh -c "psql -U `$POSTGRES_USER -d postgres -c 'DROP DATABASE IF EXISTS `"$BdAlternativa`";'"
        if ($LASTEXITCODE -ne 0) { throw "Error al limpiar BD alternativa" }

        docker compose exec -T db sh -c "psql -U `$POSTGRES_USER -d postgres -c 'CREATE DATABASE `"$BdAlternativa`";'"
        if ($LASTEXITCODE -ne 0) { throw "Error al crear BD alternativa" }

        docker compose exec -T db sh -c "pg_restore -U `$POSTGRES_USER -d `"$BdAlternativa`" --clean --if-exists --no-owner /tmp/$($DumpFile.Name)"
        if ($LASTEXITCODE -ne 0) { throw "Error al restaurar datos en BD alternativa $BdAlternativa" }

        # Extraer documentos en carpeta aislada sin tocar media/ ni documentos_privados/ principales
        $CarpetaPrueba = "backups\prueba_aislada_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
        New-Item -ItemType Directory -Force -Path $CarpetaPrueba | Out-Null
        if (Test-Path "$TmpDir\media") { Copy-Item "$TmpDir\media" "$CarpetaPrueba\" -Recurse -Force }
        if (Test-Path "$TmpDir\documentos_privados") { Copy-Item "$TmpDir\documentos_privados" "$CarpetaPrueba\" -Recurse -Force }

        Write-Host "[5/5] Evidencia DESPUÉS (entorno aislado):" -ForegroundColor Cyan
        $DespuesAislado = Get-ChildItem -Path $CarpetaPrueba -Recurse -File -ErrorAction SilentlyContinue
        Write-Host " -> Archivos recuperados en $CarpetaPrueba : $($DespuesAislado.Count)"
        $DespuesAislado | Select-Object FullName, Length | Format-Table -AutoSize
        Write-Host "Restauración en BD alternativa completada sin alterar el entorno principal." -ForegroundColor Green
    }
    else {
        Write-Host "[4/5] Generando respaldo preventivo obligatorio antes de sobrescribir..." -ForegroundColor Yellow
        $FechaPrev = Get-Date -Format "yyyyMMdd_HHmmss"
        $CarpetaPrev = "backups\preventivo_pre_restore_$FechaPrev"
        New-Item -ItemType Directory -Force -Path $CarpetaPrev | Out-Null

        docker compose exec -T db sh -c "pg_dump -U `$POSTGRES_USER -d `$POSTGRES_DB -F c -f /tmp/prev_$FechaPrev.dump"
        if ($LASTEXITCODE -ne 0) { throw "Falló pg_dump preventivo. Se detiene la restauración." }

        docker compose cp "db:/tmp/prev_$FechaPrev.dump" "$CarpetaPrev\prev_$FechaPrev.dump"
        if ($LASTEXITCODE -ne 0) { throw "Falló la copia del respaldo preventivo desde Docker. Se detiene la restauración." }

        docker compose exec -T db rm -f "/tmp/prev_$FechaPrev.dump"
        if ($LASTEXITCODE -ne 0) { throw "Error al limpiar dump preventivo en contenedor." }

        if ((Test-Path "media") -or (Test-Path "documentos_privados")) {
            $RutasPrev = @()
            if (Test-Path "media") { $RutasPrev += "media" }
            if (Test-Path "documentos_privados") { $RutasPrev += "documentos_privados" }
            Compress-Archive -Path $RutasPrev -DestinationPath "$CarpetaPrev\prev_archivos_$FechaPrev.zip" -Force
        }

        # Reemplazar archivos locales solo ahora que todo está validado y respaldado
        if ($ZipFile) {
            if (Test-Path "media") { Remove-Item "media\*" -Recurse -Force }
            if (Test-Path "documentos_privados") { Remove-Item "documentos_privados\*" -Recurse -Force }

            if (Test-Path "$TmpDir\media") {
                New-Item -ItemType Directory -Force -Path "media" | Out-Null
                Copy-Item "$TmpDir\media\*" "media\" -Recurse -Force
            }
            if (Test-Path "$TmpDir\documentos_privados") {
                New-Item -ItemType Directory -Force -Path "documentos_privados" | Out-Null
                Copy-Item "$TmpDir\documentos_privados\*" "documentos_privados\" -Recurse -Force
            }
        }

        # Restaurar base de datos principal
        docker compose exec -T db sh -c "pg_restore -U `$POSTGRES_USER -d `$POSTGRES_DB --clean --if-exists --no-owner /tmp/$($DumpFile.Name)"
        if ($LASTEXITCODE -ne 0) { throw "La restauración de la base de datos quedó incompleta. No se reiniciará la plataforma." }

        # 5. EVIDENCIA DESPUÉS Y REINICIO CONDICIONADO
        Write-Host "[5/5] Registrando evidencia DESPUÉS de la restauración..." -ForegroundColor Cyan
        $DespuesFiles = Get-ChildItem -Path "media", "documentos_privados" -Recurse -File -ErrorAction SilentlyContinue
        Write-Host " -> Archivos recuperados en entorno principal: $($DespuesFiles.Count)"
        $DespuesFiles | Select-Object FullName, Length | Format-Table -AutoSize

        Write-Host "Reiniciando servicio web tras restauración íntegra..." -ForegroundColor Yellow
        docker compose restart web
        if ($LASTEXITCODE -ne 0) { throw "Error al reiniciar el contenedor web." }

        Write-Host "Restauración completada y plataforma reiniciada correctamente." -ForegroundColor Green
    }
}
finally {
    # Limpiar archivos temporales locales y del contenedor siempre (RNF03)
    docker compose exec -T db rm -f "/tmp/$($DumpFile.Name)" 2>$null | Out-Null
    Remove-Item $TmpDir -Recurse -Force -ErrorAction SilentlyContinue
}
