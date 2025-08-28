@echo off
REM Prefer 'py' if available, otherwise try 'python'
where py >nul 2>&1
if %errorlevel%==0 (
    set PYTHON=py
) else (
    where python >nul 2>&1
    if %errorlevel%==0 (
        set PYTHON=python
    ) else (
        echo ERROR: Neither 'py' nor 'python' was found in PATH.
        pause
        exit /b 1
    )
)

REM Create a virtual environment and install dependencies
%PYTHON% -m venv env

REM Activate the venv
call env\Scripts\activate.bat

REM Use the same interpreter to run pip
%PYTHON% -m pip install --upgrade pip
%PYTHON% -m pip install -r requirements.txt

echo Environment setup complete.
pause
