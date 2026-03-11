@echo off
setlocal

REM Build onefile del componente standalone (RelojDigital)
REM Requiere: pip install -r requirements.txt & pip install -r requirements-dev.txt

cd /d "%~dp0"

if exist "dist\RelojDigital.exe" del /f /q "dist\RelojDigital.exe"

pyinstaller --noconfirm --clean --onefile --windowed --name "RelojDigital" "demo_reloj.py"

if exist "dist\RelojDigital.exe" (
  echo OK: EXE generado en .\dist\RelojDigital.exe
) else (
  echo ERROR: No se pudo generar el EXE
  exit /b 1
)
