@echo off
REM Create a virtual environment and install dependencies
python -m venv env
env\Scripts\activate.bat
pip install -r requirements.txt
echo Environment setup complete.
pause
