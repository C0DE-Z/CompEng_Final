@echo off
title MecanumBot Driver Station
echo ===================================================
echo     MecanumBot Driver Station Launcher
echo ===================================================
echo.

echo [INFO] Navigating to driver_station directory...
cd /d "%~dp0driver_station"

echo [INFO] Starting Python Driver Station...
echo.
python main.py

if %errorlevel% neq 0 (
    echo.
    echo ===================================================
    echo  [ERROR] Driver station crashed or failed to start.
    echo  Please ensure all python requirements are installed:
    echo  pip install -r requirements.txt
    echo ===================================================
    echo.
    pause
)
