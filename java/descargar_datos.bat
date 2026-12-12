@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

if not exist datos mkdir datos

echo Descargando MNIST en datos\ ...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$base = 'https://storage.googleapis.com/cvdf-datasets/mnist/';" ^
  "$archivos = @('train-images-idx3-ubyte.gz','train-labels-idx1-ubyte.gz','t10k-images-idx3-ubyte.gz','t10k-labels-idx1-ubyte.gz');" ^
  "foreach ($f in $archivos) {" ^
  "  $salida = Join-Path 'datos' $f;" ^
  "  if (Test-Path $salida) { Write-Host 'Ya existe:' $f; continue }" ^
  "  Write-Host 'Descargando' $f;" ^
  "  Invoke-WebRequest ($base + $f) -OutFile $salida -UseBasicParsing" ^
  "}"

if errorlevel 1 (
  echo.
  echo No se pudieron descargar los datos. Revisa tu conexion.
  pause
  exit /b 1
)

echo.
echo Datos listos en java\datos\.
dir /b datos
pause
