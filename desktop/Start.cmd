@echo off
setlocal
cd /d "%~dp0"
python -I -c "import sys;sys.exit(sys.version_info[:2]!=(3,12))" >nul 2>nul
if errorlevel 1 (
 py -3.12 -I -c "import sys" >nul 2>nul
 if errorlevel 1 (
  echo Python 3.12 x64 is required. See START-HERE.txt
  pause
  exit /b 1
 )
 py -3.12 -I -X utf8 desktop.py
) else (
 python -I -X utf8 desktop.py
)
if errorlevel 1 pause
