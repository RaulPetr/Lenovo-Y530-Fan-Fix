@echo off
setlocal EnableDelayedExpansion

:: ============================================================================
:: Lenovo Y530 FanFix Service - Enhanced Version
:: ============================================================================

:: Configuration Section - Edit these values to customize behavior
set TEMP_THRESHOLD=80          ; Temperature above which fans should turn ON (°C)
set MIN_TEMP_TO_OFF=55         ; Temperature below which fans can be OFF (°C)
set FAN_DELAY_SECONDS=10       ; Hysteresis delay in seconds (prevents rapid cycling)
set STARTUP_DELAY_SECONDS=30   ; Delay before starting (gives system time to stabilize)
set LOG_FILE=%TEMP%\LenovoFanFix.log  ; Log file location

:: Check if ec-probe.exe exists
if not exist "ec-probe.exe" (
    echo ERROR: ec-probe.exe not found. Please install Notebook Fan Control.
    pause
    exit /b 1
)

echo Starting Lenovo Y530 FanFix Service...
timeout /t %STARTUP_DELAY_SECONDS% >nul

:: Initialize log file
(
    echo ========================================
    echo Lenovo Y530 FanFix Service Log
    echo Started at: %date% %time%
    echo Configuration: TEMP_THRESHOLD=%TEMP_THRESHOLD%, MIN_TEMP_TO_OFF=%MIN_TEMP_TO_OFF%, FAN_DELAY=%FAN_DELAY_SECONDS%
    echo ========================================
) > "%LOG_FILE%"

:: Main monitoring loop
:loop
for /f "tokens=*" %%a in ('ec-probe.exe read 171') do set state=%%a
set state=!state:~0,1!

for /f "tokens=*" %%a in ('ec-probe.exe read 0x56') do set temp=%%a
set temp=!temp:~0,2!

for /f "tokens=*" %%a in ('ec-probe.exe read 0xfe') do set fan=%%a
set fan=!fan:~0,2!

:: Get current time for logging
for /f tokens=1-3 delims^.-^ %%t in ("%date%") do set curtime=%%t%%t
for /f tokens=1-4 delims=: %%t in ("%time%") do (
    if "%time%"=="" goto :eof
    set curtime=!curtime!:!t!=%%t!
)

:: Log to file and display
echo !curtime!: state=!state!, temp=!temp!°C, fan=!fan%! >> "%LOG_FILE%"
echo !curtime!: state=!state!, temp=!temp!°C, fan=!fan%!

:: Check conditions with proper logic
if "!temp!" geq "!TEMP_THRESHOLD!" if "!state!" equ "9" (
    echo Temp above threshold - enabling fans...
    ec-probe.exe write 171 0x00 >> "%LOG_FILE%"
) else if "!temp!" lss "!MIN_TEMP_TO_OFF!" if "!fan!" equ "0" if "!state!" equ "0" (
    echo Temp below threshold and fans off - disabling fans...
    ec-probe.exe write 171 0x09 >> "%LOG_FILE%"
)

timeout /t !FAN_DELAY_SECONDS! >nul
goto loop

:: Graceful shutdown handling (Ctrl+C)
:EOF
echo.
echo Press Ctrl+C to stop the service.
pause
exit /b 0
