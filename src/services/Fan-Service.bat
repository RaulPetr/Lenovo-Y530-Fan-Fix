@echo off
setlocal EnableDelayedExpansion

:: Lenovo Y530 FanFix Service

set "TEMP_THRESHOLD=80"
set "MIN_TEMP_TO_OFF=55"
set "FAN_DELAY_SECONDS=10"
set "STARTUP_DELAY_SECONDS=10"
if not defined FANFIX_LOG_FILE set "FANFIX_LOG_FILE=%ProgramData%\LenovoFanFix\LenovoFanFix.log"
set "LOG_FILE=%FANFIX_LOG_FILE%"
for %%I in ("%LOG_FILE%") do set "LOG_DIR=%%~dpI"
if not exist "!LOG_DIR!" mkdir "!LOG_DIR!" >nul 2>&1
if not exist "!LOG_DIR!" (
    echo ERROR: cannot create log directory for "%LOG_FILE%"
    exit /b 1
)

where ec-probe.exe >nul 2>&1
if errorlevel 1 (
    echo ERROR: ec-probe.exe not found. Please install Notebook Fan Control.
    exit /b 1
)

echo Starting Lenovo Y530 FanFix Service...
set /a "PING_COUNT=%STARTUP_DELAY_SECONDS%+1"
ping -n %PING_COUNT% -w 1000 127.0.0.1 >nul

(
    echo ========================================
    echo Lenovo Y530 FanFix Service Log
    echo Started at: %date% %time%
    echo Configuration: TEMP_THRESHOLD=%TEMP_THRESHOLD%, MIN_TEMP_TO_OFF=%MIN_TEMP_TO_OFF%, FAN_DELAY=%FAN_DELAY_SECONDS%
    echo ========================================
) >> "%LOG_FILE%"

:loop
set "state="
set "temp="
set "raw_fan="

for /f "tokens=1" %%a in ('ec-probe.exe read 171 2^>nul') do if not defined state set "state=%%a"
for /f "tokens=1" %%a in ('ec-probe.exe read 0x56 2^>nul') do if not defined temp set "temp=%%a"
for /f "tokens=1" %%a in ('ec-probe.exe read 0xfe 2^>nul') do if not defined raw_fan set "raw_fan=%%a"

if not defined state goto probe_failed
if not defined temp goto probe_failed
if not defined raw_fan goto probe_failed

set "state=!state: =!"
set "temp=!temp: =!"
set "raw_fan=!raw_fan: =!"

for /f "tokens=1 delims=.," %%a in ("!temp!") do set "temp=%%a"
if "!state:~0,2!"=="0x" set "state=!state:~2!"

for /f "delims=0123456789" %%a in ("!state!") do goto probe_failed
for /f "delims=0123456789" %%a in ("!temp!") do goto probe_failed
for /f "delims=0123456789" %%a in ("!raw_fan!") do goto probe_failed

set /a "state=!state!" 2>nul
set /a "temp=!temp!" 2>nul
set /a "raw_fan=!raw_fan!" 2>nul

set /a "fan=(!raw_fan!*100)/41"
if !fan! gtr 100 set "fan=100"
if !fan! lss 0 set "fan=0"

if !state! equ 9 (
    set "fan_state=OFF"
) else (
    set "fan_state=ON"
)

set "curtime=%date% %time%"
echo !curtime!, fan_state=!fan_state!, temperature=!temp! C, fan_percentage=!fan!%% >> "!LOG_FILE!"
echo !curtime!: fan_state=!fan_state!, temperature=!temp! C, fan_percentage=!fan!%%

if !temp! geq %TEMP_THRESHOLD% if !state! equ 9 call :set_fan 0x00 "turned ON fans"
if !temp! lss %MIN_TEMP_TO_OFF% if !fan! equ 0 if !state! equ 0 call :set_fan 0x09 "turned OFF fans"

set /a "PING_COUNT=%FAN_DELAY_SECONDS%+1"
ping -n %PING_COUNT% -w 1000 127.0.0.1 >nul
goto loop

:probe_failed
set "curtime=%date% %time%"
echo !curtime!: ec-probe read failed >> "%LOG_FILE%"
echo !curtime!: ec-probe read failed
set /a "PING_COUNT=%FAN_DELAY_SECONDS%+1"
ping -n %PING_COUNT% -w 1000 127.0.0.1 >nul
goto loop

:set_fan
ec-probe.exe write 171 %~1 2>nul
if errorlevel 1 (
    set "curtime=%date% %time%"
    echo !curtime!: ec-probe write failed >> "%LOG_FILE%"
    echo !curtime!: ec-probe write failed
    exit /b 1
)
set "curtime=%date% %time%"
echo !curtime!: %~2 >> "%LOG_FILE%"
echo %~2
exit /b 0
