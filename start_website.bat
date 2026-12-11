@echo off
cd /d "%~dp0"
title UNIMAS Food Court
echo Starting UNIMAS Food Court website...
where py >nul 2>nul
if %errorlevel%==0 (
    py main.py
    goto :done
)
where python >nul 2>nul
if %errorlevel%==0 (
    python main.py
    goto :done
)
echo.
echo Python was not found. Please install Python 3.10 or newer from https://www.python.org/downloads/
echo Tick "Add python.exe to PATH" during installation, then double-click this file again.
:done
pause
