@echo off
echo ESP32 Firmware Uploader
echo ===================================================
echo.

:: Detect pio command
set "PIO_PATH=pio"
where pio >nul 2>nul
if %errorlevel% equ 0 goto start_upload

if exist "%APPDATA%\Python\Python312\Scripts\pio.exe" (
    set "PIO_PATH=%APPDATA%\Python\Python312\Scripts\pio.exe"
    goto start_upload
)

if exist "%USERPROFILE%\AppData\Roaming\Python\Python312\Scripts\pio.exe" (
    set "PIO_PATH=%USERPROFILE%\AppData\Roaming\Python\Python312\Scripts\pio.exe"
    goto start_upload
)

echo [ERROR] PlatformIO CLI pio.exe was not found in PATH or AppData.
echo Please ensure PlatformIO is installed.
echo.
goto end_error

:start_upload
echo [INFO] Found PlatformIO at: %PIO_PATH%
echo [INFO] Navigating to Comp_Eng_Final directory...
cd /d "%~dp0Comp_Eng_Final"

echo [INFO] Uploading firmware to ESP32...
echo.
"%PIO_PATH%" run --target upload

if %errorlevel% neq 0 goto upload_failed

echo.
echo ===================================================
echo  [SUCCESS] Firmware uploaded successfully!
echo ===================================================
goto end_ok

:upload_failed
echo.
echo ===================================================
echo  [ERROR] Upload failed. Please check:
echo  1. ESP32 is plugged in via USB.
echo  2. Correct drivers are installed (CP210x or CH340).
echo  3. No other serial monitors (like Arduino Serial) are open.
echo ===================================================
goto end_error

:end_error
echo.
echo Press any key to exit...
pause >nul
exit /b 1

:end_ok
echo.
echo Press any key to exit...
pause >nul
exit /b 0
