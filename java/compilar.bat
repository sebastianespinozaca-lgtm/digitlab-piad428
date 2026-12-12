@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

where javac >nul 2>nul
if errorlevel 1 (
  echo No se encontro javac. Instala un JDK 8 o superior y agregalo al PATH.
  pause
  exit /b 1
)

if exist out rmdir /s /q out
mkdir out

set "ARCHIVOS="
for /r "%~dp0src" %%f in (*.java) do call set ARCHIVOS=%%ARCHIVOS%% "%%f"

javac -encoding UTF-8 -source 1.8 -target 1.8 -d out %ARCHIVOS%
if errorlevel 1 (
  echo.
  echo Fallo la compilacion.
  pause
  exit /b 1
)

jar cfe digitlab.jar pe.senati.digitlab.Main -C out .
if errorlevel 1 (
  echo.
  echo Fallo el empaquetado del JAR.
  pause
  exit /b 1
)

echo.
echo Listo: digitlab.jar
pause
