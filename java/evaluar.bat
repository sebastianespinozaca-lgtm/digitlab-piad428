@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

java -jar digitlab.jar --evaluar
pause
