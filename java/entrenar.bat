@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

if not exist datos\train-images-idx3-ubyte.gz (
  echo Faltan los datos de MNIST. Ejecuta primero descargar_datos.bat
  pause
  exit /b 1
)

java -jar digitlab.jar --entrenar --epocas 10 --exportar ..\web
if errorlevel 1 (
  echo.
  echo El entrenamiento fallo.
  pause
  exit /b 1
)

echo.
echo Modelo y pagina web actualizados.
pause
