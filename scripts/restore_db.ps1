param(
    [Parameter(Mandatory=$true)]
    [string]$CarpetaRespaldo,

    [Parameter(Mandatory=$false)]
    [string]$BdAlternativa = ""
)

$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.IO.Compression.FileSystem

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

# 2. EXTRAER Y VALIDAR ESTRUCTURA EN CARPETA TEMPORAL ANTES DE BORRAR NADA
Write-Host "[2/5] Extrayendo y validando estructura en carpeta temporal..." -ForegroundColor Yellow
$TmpDir = Join-Path ([System.IO.Path]::GetTempPath()) ("fsv_restore_" + [System.Guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $TmpDir | Out-Null
$WebDetenido = $false
$MantenerWebDetenido = $false

try {
    if ($ZipFile) {
        Expand-Archive -Path $ZipFile.FullName -DestinationPath $TmpDir -Force

        $TieneMedia = Test-Path "$TmpDir\media"
        $TienePrivados = Test-Path "$TmpDir\documentos_privados"
        if (-not $TieneMedia -and -not $TienePrivados) {
            throw "Estructura inválida en $($ZipFile.Name). Faltan directorios 'media' o 'documentos_privados'."
        }

        $ArchivosExtraidos = Get-ChildItem -Path "$TmpDir\media", "$TmpDir\documentos_privados" -Recurse -File -ErrorAction SilentlyContinue
        if ($ArchivosExtraidos.Count -eq 0) {
            throw "Los directorios de documentos en el archivo ZIP están vacíos; se cancela la operación."
        }
    }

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
        if ($BdAlternativa -notmatch '^[a-zA-Z0-9_]+$') {
            throw "Nombre de base alternativa inválido. Use solo letras, números y guiones bajos."
        }

        $BdPrincipal = (docker compose exec -T db sh -c 'printf "%s" "$POSTGRES_DB"' | Out-String).Trim()
        if ($BdAlternativa -eq $BdPrincipal -or $BdAlternativa -in @("postgres", "template0", "template1")) {
            throw "La base alternativa ('$BdAlternativa') no puede coincidir con la base principal ('$BdPrincipal') ni con bases del sistema."
        }

        $DbExiste = (docker compose exec -T db sh -c "psql -U `$POSTGRES_USER -d postgres -tAc `"SELECT 1 FROM pg_database WHERE datname='$BdAlternativa'`"" | Out-String).Trim()
        if ($DbExiste -eq "1") {
            Write-Warning "La base de datos alternativa '$BdAlternativa' ya existe y será eliminada."
            $ConfAlt = Read-Host "Escriba exactamente CONFIRMAR para eliminarla y continuar"
            if ($ConfAlt -ne "CONFIRMAR") {
                throw "Operación cancelada por el usuario."
            }
            docker compose exec -T db sh -c "psql -U `$POSTGRES_USER -d postgres -c 'DROP DATABASE `"$BdAlternativa`";'"
            if ($LASTEXITCODE -ne 0) { throw "Error al eliminar BD alternativa existente" }
        }

        Write-Host "[4/5] Ejecutando restauración aislada en BD alternativa: $BdAlternativa..." -ForegroundColor Yellow
        docker compose exec -T db sh -c "psql -U `$POSTGRES_USER -d postgres -c 'CREATE DATABASE `"$BdAlternativa`";'"
        if ($LASTEXITCODE -ne 0) { throw "Error al crear BD alternativa" }

        docker compose exec -T db sh -c "pg_restore -U `$POSTGRES_USER -d `"$BdAlternativa`" --exit-on-error --single-transaction --no-owner /tmp/$($DumpFile.Name)"
        if ($LASTEXITCODE -ne 0) { throw "Error al restaurar datos en BD alternativa $BdAlternativa" }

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
        Write-Host "==================================================================" -ForegroundColor Red
        Write-Host "ADVERTENCIA CRÍTICA: Está a punto de sobrescribir la base de datos" -ForegroundColor Red
        Write-Host "principal y los documentos actuales de Fundación Sangre Verde." -ForegroundColor Red
        Write-Host "==================================================================" -ForegroundColor Red
        $Confirmacion = Read-Host "Escriba exactamente CONFIRMAR para continuar"
        if ($Confirmacion -ne "CONFIRMAR") {
            throw "Restauración cancelada por el usuario."
        }

        Write-Host "[4/5] Deteniendo servicio web antes de intervenir el entorno principal..." -ForegroundColor Yellow
        docker compose stop web
        if ($LASTEXITCODE -ne 0) { throw "Error al detener el contenedor web." }
        $WebDetenido = $true

        Write-Host "Generando y verificando respaldo preventivo obligatorio..." -ForegroundColor Yellow
        $FechaPrev = Get-Date -Format "yyyyMMdd_HHmmss"
        $CarpetaPrev = "backups\preventivo_pre_restore_$FechaPrev"
        New-Item -ItemType Directory -Force -Path $CarpetaPrev | Out-Null

        $PrevDumpName = "prev_$FechaPrev.dump"
        $PrevDumpLocal = "$CarpetaPrev\$PrevDumpName"
        docker compose exec -T db sh -c "pg_dump -U `$POSTGRES_USER -d `$POSTGRES_DB -F c -f /tmp/$PrevDumpName"
        if ($LASTEXITCODE -ne 0) { throw "Falló pg_dump preventivo. Se detiene la restauración." }

        docker compose cp "db:/tmp/$PrevDumpName" $PrevDumpLocal
        if ($LASTEXITCODE -ne 0) { throw "Falló la copia del respaldo preventivo desde Docker." }

        docker compose exec -T db rm -f "/tmp/$PrevDumpName"
        if ($LASTEXITCODE -ne 0) { throw "Error al limpiar dump preventivo en contenedor." }

        $HashPrevDb = (Get-FileHash $PrevDumpLocal -Algorithm SHA256).Hash
        $HashPrevDb | Out-File "$PrevDumpLocal.sha256" -Encoding ascii
        if ((Get-Content "$PrevDumpLocal.sha256").Trim() -ne $HashPrevDb) {
            throw "Falló verificación SHA-256 del dump preventivo."
        }

        docker compose cp $PrevDumpLocal "db:/tmp/$PrevDumpName"
        docker compose exec -T db sh -c "pg_restore --list /tmp/$PrevDumpName > /dev/null"
        $DumpPrevValido = $LASTEXITCODE
        docker compose exec -T db rm -f "/tmp/$PrevDumpName"
        if ($DumpPrevValido -ne 0) { throw "El dump preventivo generado no es legible con pg_restore --list." }

        $RutasPrev = @()
        if (Test-Path "media") { $RutasPrev += "media" }
        if (Test-Path "documentos_privados") { $RutasPrev += "documentos_privados" }

        if ($RutasPrev.Count -gt 0) {
            $PrevZipLocal = "$CarpetaPrev\prev_archivos_$FechaPrev.zip"
            Compress-Archive -Path $RutasPrev -DestinationPath $PrevZipLocal -Force

            $HashPrevZip = (Get-FileHash $PrevZipLocal -Algorithm SHA256).Hash
            $HashPrevZip | Out-File "$PrevZipLocal.sha256" -Encoding ascii

            $ZipPrevRead = [System.IO.Compression.ZipFile]::OpenRead((Resolve-Path $PrevZipLocal))
            try {
                $EntradasPrev = $ZipPrevRead.Entries | ForEach-Object { $_.FullName -replace '\\', '/' }
                foreach ($dir in $RutasPrev) {
                    if (-not ($EntradasPrev | Where-Object { $_ -like "$dir/*" })) {
                        throw "El respaldo preventivo no contiene la estructura de carpeta '$dir/'."
                    }
                }
            }
            finally {
                $ZipPrevRead.Dispose()
            }
        }
        $RollbackDocs = Join-Path $TmpDir "rollback_docs"
        New-Item -ItemType Directory -Force -Path $RollbackDocs | Out-Null
        $BdModificada = $false
        $DocsModificados = $false

        try {
            Write-Host "Restaurando base de datos principal..." -ForegroundColor Yellow
            $BdModificada = $true
            docker compose exec -T db sh -c "pg_restore -U `$POSTGRES_USER -d `$POSTGRES_DB --exit-on-error --single-transaction --clean --if-exists --no-owner /tmp/$($DumpFile.Name)"
            if ($LASTEXITCODE -ne 0) { throw "La restauración de PostgreSQL falló." }

            if ($ZipFile) {
                Write-Host "Base de datos restaurada con éxito. Reemplazando documentos incluidos en el respaldo..." -ForegroundColor Yellow

                if (Test-Path "$TmpDir\media") {
                    if (Test-Path "media") { Copy-Item "media" "$RollbackDocs\" -Recurse -Force }
                    $DocsModificados = $true
                    if (Test-Path "media") { Remove-Item "media" -Recurse -Force }
                    New-Item -ItemType Directory -Force -Path "media" | Out-Null
                    Copy-Item "$TmpDir\media\*" "media\" -Recurse -Force
                } else {
                    Write-Host " -> Carpeta 'media/' no incluida en el respaldo; se conserva intacta." -ForegroundColor Cyan
                }

                if (Test-Path "$TmpDir\documentos_privados") {
                    if (Test-Path "documentos_privados") { Copy-Item "documentos_privados" "$RollbackDocs\" -Recurse -Force }
                    $DocsModificados = $true
                    if (Test-Path "documentos_privados") { Remove-Item "documentos_privados" -Recurse -Force }
                    New-Item -ItemType Directory -Force -Path "documentos_privados" | Out-Null
                    Copy-Item "$TmpDir\documentos_privados\*" "documentos_privados\" -Recurse -Force
                } else {
                    Write-Host " -> Carpeta 'documentos_privados/' no incluida en el respaldo; se conserva intacta." -ForegroundColor Cyan
                }
            }
        }
        catch {
            Write-Warning "ERROR DETECTADO: Ejecutando recuperación ante fallos (rollback)..."
            $RollbackOk = $true

            if ($DocsModificados) {
                if (Test-Path "$TmpDir\media") {
                    if (Test-Path "media") { Remove-Item "media" -Recurse -Force }
                    if (Test-Path "$RollbackDocs\media") { Move-Item "$RollbackDocs\media" ".\" -Force }
                }
                if (Test-Path "$TmpDir\documentos_privados") {
                    if (Test-Path "documentos_privados") { Remove-Item "documentos_privados" -Recurse -Force }
                    if (Test-Path "$RollbackDocs\documentos_privados") { Move-Item "$RollbackDocs\documentos_privados" ".\" -Force }
                }
                Write-Warning " -> Documentos restaurados a su estado previo."
            }

            if ($BdModificada) {
                docker compose cp $PrevDumpLocal "db:/tmp/$PrevDumpName" 2>$null | Out-Null
                $CpOk = ($LASTEXITCODE -eq 0)

                if ($CpOk) {
                    docker compose exec -T db sh -c "pg_restore -U `$POSTGRES_USER -d `$POSTGRES_DB --exit-on-error --single-transaction --clean --if-exists --no-owner /tmp/$PrevDumpName" 2>$null | Out-Null
                    $RestorePrevOk = ($LASTEXITCODE -eq 0)
                } else {
                    $RestorePrevOk = $false
                }

                if ($RestorePrevOk) {
                    docker compose exec -T db sh -c "psql -U `$POSTGRES_USER -d `$POSTGRES_DB -c 'SELECT 1;' > /dev/null" 2>$null | Out-Null
                    $PingOk = ($LASTEXITCODE -eq 0)
                } else {
                    $PingOk = $false
                }

                docker compose exec -T db rm -f "/tmp/$PrevDumpName" 2>$null | Out-Null

                if ($CpOk -and $RestorePrevOk -and $PingOk) {
                    Write-Warning " -> Base de datos revertida y verificada con éxito usando el respaldo preventivo."
                } else {
                    Write-Error " [CRÍTICO] Falló el rollback de la base de datos."
                    $RollbackOk = $false
                }
            }

            if (-not $RollbackOk) {
                $MantenerWebDetenido = $true
                Write-Host "==================================================================" -ForegroundColor Red
                Write-Host "[EMERGENCIA] La recuperación falló. El servicio web permanece DETENIDO." -ForegroundColor Red
                Write-Host "Respaldos conservados para recuperación manual:" -ForegroundColor Yellow
                Write-Host "  - Respaldo preventivo: $CarpetaPrev" -ForegroundColor Yellow
                Write-Host "  - Respaldo seleccionado: $CarpetaRespaldo" -ForegroundColor Yellow
                Write-Host "==================================================================" -ForegroundColor Red
            }

            throw
        }

        Write-Host "[5/5] Registrando evidencia DESPUÉS de la restauración..." -ForegroundColor Cyan
        $DespuesFiles = Get-ChildItem -Path "media", "documentos_privados" -Recurse -File -ErrorAction SilentlyContinue
        Write-Host " -> Archivos recuperados en entorno principal: $($DespuesFiles.Count)"
        $DespuesFiles | Select-Object FullName, Length | Format-Table -AutoSize

        Write-Host "Iniciando servicio web tras restauración íntegra..." -ForegroundColor Yellow
        docker compose start web
        if ($LASTEXITCODE -ne 0) { throw "Error al iniciar el contenedor web." }
        $WebDetenido = $false

        Write-Host "Restauración completada y plataforma iniciada correctamente." -ForegroundColor Green
    }
}
finally {
    if ($WebDetenido -and (-not $MantenerWebDetenido)) {
        docker compose start web 2>$null | Out-Null
    }
    docker compose exec -T db rm -f "/tmp/$($DumpFile.Name)" 2>$null | Out-Null
    Remove-Item $TmpDir -Recurse -Force -ErrorAction SilentlyContinue
}
