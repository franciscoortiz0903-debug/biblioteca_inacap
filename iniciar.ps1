$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$Python = Get-Command py -ErrorAction SilentlyContinue
if ($Python) { $PythonCmd = "py"; $PythonArgs = @("-3") }
else {
    $Python = Get-Command python -ErrorAction SilentlyContinue
    if (-not $Python) { throw "Instala Python 3.11 o superior desde python.org y vuelve a ejecutar." }
    $PythonCmd = "python"; $PythonArgs = @()
}

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    & $PythonCmd @PythonArgs -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "No se pudo crear el entorno virtual." }
}
$VenvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

& $VenvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Falló la actualización de pip." }
& $VenvPython -m pip install -r requirements/development.txt
if ($LASTEXITCODE -ne 0) { throw "Falló la instalación de dependencias." }

# Crea .env con claves aleatorias (incluida la contraseña de la base de datos).
& $VenvPython scripts/preparar_local.py
if ($LASTEXITCODE -ne 0) { throw "No se pudo preparar el archivo .env." }

# Crea la base y el usuario en MySQL (WampServer debe estar en verde).
& $VenvPython scripts/crear_base_mysql.py
if ($LASTEXITCODE -ne 0) { throw "No se pudo preparar MySQL. Abre WampServer (icono verde) y revisa DB_HOST y DB_PORT en .env." }

& $VenvPython manage.py check
if ($LASTEXITCODE -ne 0) { throw "Django detectó errores de configuración." }
& $VenvPython manage.py migrate
if ($LASTEXITCODE -ne 0) { throw "No se pudo migrar la base de datos. Revisa .env y que WampServer esté en verde." }

Write-Host ""
Write-Host "Biblioteca INACAP disponible en https://127.0.0.1:8000/" -ForegroundColor Green
Write-Host "El navegador advertirá que el certificado es autofirmado; es normal en desarrollo local."
Write-Host "Presiona Ctrl+C para detener Django. WampServer/MySQL seguirá ejecutándose."
& $VenvPython manage.py runserver_plus --cert-file localhost.crt 127.0.0.1:8000
