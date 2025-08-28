@echo off
REM Try py first, otherwise python, otherwise fail
set PYTHON=py
%PYTHON% --version >nul 2>&1
if errorlevel 1 (
    set PYTHON=python
    %PYTHON% --version >nul 2>&1
    if errorlevel 1 (
        echo ERROR: Neither 'py' nor 'python' was found in PATH.
        pause
        exit /b 1
    )
)

REM Create virtual environment
%PYTHON% -m venv env

REM Activate the venv
call env\Scripts\activate.bat

REM Upgrade pip and install dependencies
%PYTHON% -m pip install --upgrade pip
%PYTHON% -m pip install -r requirements.txt

echo Environment setup complete.
pause
