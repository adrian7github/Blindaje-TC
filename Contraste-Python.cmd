@echo off
setlocal
pushd "%~dp0" || goto missing
if not exist "editor\index.html" goto missing
if not exist "app.py" goto missing
if not exist "requirements.txt" goto missing
set "LOG=%CD%\diagnostico-TC.txt"
echo Inicio %DATE% %TIME% > "%LOG%"
if errorlevel 1 goto readonly
set "PY=.venv-TC\Scripts\python.exe"
if exist "%PY%" goto check
echo Buscando Python 3.13 o 3.12...
py -0p >>"%LOG%" 2>&1
for %%V in (3.13 3.12) do (
 py -%%V -c "import sys;print(sys.version)" >>"%LOG%" 2>&1
 if not errorlevel 1 (
  py -%%V -m venv .venv-TC >>"%LOG%" 2>&1
  if not errorlevel 1 goto check
 )
)
python -c "import sys;print(sys.version);sys.exit(sys.version_info[:2] not in [(3,12),(3,13)])" >>"%LOG%" 2>&1
if errorlevel 1 goto nopy
python -m venv .venv-TC >>"%LOG%" 2>&1
if errorlevel 1 goto envfail
:check
"%PY%" -V >>"%LOG%" 2>&1
if errorlevel 1 goto envfail
"%PY%" -c "import streamlit as st; assert st.__version__=='1.69.0'" >>"%LOG%" 2>&1
if not errorlevel 1 goto run
echo Instalando dependencias. La primera descarga puede tardar varios minutos.
"%PY%" -m pip install -r requirements.txt >>"%LOG%" 2>&1
if errorlevel 1 goto pipfail
:run
echo Iniciando Streamlit. Mantenga abierta esta ventana mientras trabaja.
"%PY%" -m streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats=false
if errorlevel 1 goto runfail
popd
exit /b 0
:nopy
echo No se encontro Python 3.13 o 3.12 utilizable. >>"%LOG%"
goto fallback
:envfail
echo Fallo el entorno virtual. Revise permisos y Python. >>"%LOG%"
goto fallback
:pipfail
echo Fallo la instalacion. Revise la conexion y los mensajes de pip. >>"%LOG%"
goto fallback
:runfail
echo Streamlit termino con error. Revise la consola. >>"%LOG%"
:fallback
type "%LOG%"
echo Registro: "%LOG%"
echo Se abrira la calculadora sin contraste Python.
call "%~dp0Iniciar-TC.cmd"
goto hold
:readonly
echo No se puede escribir en esta carpeta. Extraiga el ZIP en Documentos.
goto hold
:missing
echo Extraiga el ZIP completo antes de ejecutar el programa.
:hold
echo Para cerrar, escriba exit y pulse Enter.
cmd /k
