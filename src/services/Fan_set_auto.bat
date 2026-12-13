@echo off
setlocal

:: Check if ec-probe.exe exists
if not exist "ec-probe.exe" (
    echo ERROR: ec-probe.exe not found. Please install Notebook Fan Control.
    pause
    exit /b 1
)

echo Setting fans to AUTO mode...
cd /d "%~dp0"
cd "%CD%"
ec-probe.exe write 171 0x00
echo Fans set to AUTO successfully.
pause
exit /b 0