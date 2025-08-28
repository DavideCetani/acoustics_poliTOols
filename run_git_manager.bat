@echo off
REM Activate the virtual environment
call env\Scripts\activate.bat

REM Use the Python interpreter from the venv
set VENV_PYTHON=%CD%\env\Scripts\python.exe

REM Run Git Manager minimized
start /min "" "%VENV_PYTHON%" git_manager.py
