@echo off
REM Run the main application
call env\Scripts\activate.bat
start /min /b python app.py
