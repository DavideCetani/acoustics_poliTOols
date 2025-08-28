@echo off
REM Path al Python del venv
set VENV_PYTHON=%CD%\env\Scripts\python.exe

REM Controlla che esista il Python del venv
if not exist "%VENV_PYTHON%" (
    echo ERROR: Python not found in venv. Make sure you ran the setup script.
    pause
    exit /b 1
)

REM Run the main application minimized
start /min "" "%VENV_PYTHON%" app.py
