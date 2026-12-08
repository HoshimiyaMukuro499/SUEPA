@echo off
REM Build a single-file Windows executable with the gel annotation icon.
REM Requires: pip install pyinstaller
cd /d "%~dp0"

python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name SUEPA ^
  --icon suepa.ico ^
  --add-data "suepa.png;." ^
  --add-data "suepa.ico;." ^
  --exclude-module pandas ^
  --exclude-module IPython --exclude-module jupyter --exclude-module notebook ^
  --exclude-module PyQt5 --exclude-module PyQt6 ^
  --exclude-module PySide2 --exclude-module PySide6 ^
  --exclude-module wx --exclude-module sphinx --exclude-module pytest ^
  --hidden-import suepa_quant --hidden-import openpyxl ^
  --hidden-import scipy.optimize --hidden-import scipy.special ^
  suepa.py

if errorlevel 1 (
  echo.
  echo Build failed.
) else (
  echo.
  echo Built: dist\SUEPA.exe
)
pause
