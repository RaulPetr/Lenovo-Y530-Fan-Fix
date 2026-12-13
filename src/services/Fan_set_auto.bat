@echo off
setlocal

where ec-probe.exe >nul 2>&1
if errorlevel 1 (
    echo ERROR: ec-probe.exe not found. Please install Notebook Fan Control.
    pause
    exit /b 1
)

echo Setting fans to AUTO mode...
ec-probe.exe write 171 0x00
if errorlevel 1 (
    echo ERROR: failed to set fans to AUTO.
    pause
    exit /b 1
)
echo Fans set to AUTO successfully.
pause
exit /b 0