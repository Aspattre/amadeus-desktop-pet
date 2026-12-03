@echo off
rem AVK desktop pet - standalone launcher
setlocal
set "PY=C:\Users\BL340\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\pythonw.exe"
if not exist "%PY%" set "PY=pythonw"
cd /d "%~dp0"
start "" "%PY%" pet_app.py
