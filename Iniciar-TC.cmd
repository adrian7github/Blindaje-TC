@echo off
setlocal
set "APP=%~dp0Blindaje-TC-v1.0-RC9.html"
if not exist "%APP%" goto missing
start "" "%APP%"
if errorlevel 1 goto browser
exit /b 0
:missing
echo Extraiga todo el ZIP antes de abrir Iniciar-TC.cmd.
echo Falta el archivo "%APP%"
goto hold
:browser
echo Abra "%APP%" con Chrome o Edge.
:hold
echo Escriba exit para cerrar esta ventana.
cmd /k
