@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" goto dependencies
where py >nul 2>nul
if errorlevel 1 (
  echo Install Python 3.11 or newer from python.org, including Tk and the Python launcher.
  echo Then double-click this file again.
  pause
  exit /b 1
)
echo First setup creates a private Python environment and downloads the listed flashing tools from PyPI.
choice /m "Continue"
if errorlevel 2 exit /b 0
py -3 -m venv .venv
if errorlevel 1 goto failed
:dependencies
.venv\Scripts\python.exe -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto failed
.venv\Scripts\python.exe flash_helper.py
if errorlevel 1 goto failed
exit /b 0
:failed
echo Setup could not start. No automatic recovery or flash erase was attempted.
pause
exit /b 1
