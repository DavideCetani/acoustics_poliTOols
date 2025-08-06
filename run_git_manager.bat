@echo off
REM Run the Git Manager application
call env\Scripts\activate.bat
start /min python git_manager.py
