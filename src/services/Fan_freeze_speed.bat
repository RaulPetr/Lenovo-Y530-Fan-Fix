@echo off
setlocal

where ec-probe.exe >nul 2>&1
if errorlevel 1 (
    echo ERROR: ec-probe.exe not found. Please install Notebook Fan Control.
    pause
    exit /b 1
)

echo Freezing fans to OFF position...
ec-probe.exe write 171 0x09
if errorlevel 1 (
    echo ERROR: failed to set fans to OFF.
    pause
    exit /b 1
)
echo Fans turned OFF successfully.
pause
exit /b 0