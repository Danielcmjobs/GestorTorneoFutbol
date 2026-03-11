@echo off
setlocal

REM Build onefile EXE (Windows)
REM Requisitos:
REM   .\.venv\Scripts\python.exe
REM   pip install -r requirements.txt
REM   pip install -r requirements-dev.txt

cd /d "%~dp0"

if not exist ".\.venv\Scripts\python.exe" (
  echo ERROR: No existe .venv. Crea el venv primero.
  exit /b 1
)

".\.venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean TorneoFutbol.spec
if errorlevel 1 (
  echo ERROR: Fallo PyInstaller.
  exit /b 1
)

echo OK: EXE generado en .\dist\TorneoFutbol.exe
endlocal
