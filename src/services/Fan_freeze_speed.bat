@echo off
setlocal

:: Check if ec-probe.exe exists
if not exist "ec-probe.exe" (
    echo ERROR: ec-probe.exe not found. Please install Notebook Fan Control.
    pause
    exit /b 1
)

echo Freezing fans to OFF position...
cd /d "%~dp0"
cd "%CD%"
ec-probe.exe write 171 0x09
echo Fans turned OFF successfully.
pause
exit /b 0