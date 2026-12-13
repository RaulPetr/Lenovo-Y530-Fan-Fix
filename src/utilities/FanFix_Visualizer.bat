@echo off
setlocal EnableDelayedExpansion

:: ============================================================================
:: Lenovo FanFix Log Visualizer
:: Displays real-time log analysis with ASCII charts
:: Usage: FanFix_Visualizer.bat [log_file]
:: If no argument provided, reads from %ProgramData%\LenovoFanFix\LenovoFanFix.log
:: ============================================================================

set "LOG_FILE=%~1"
if "!LOG_FILE!"=="" set "LOG_FILE=%ProgramData%\LenovoFanFix\LenovoFanFix.log"
if not exist "!LOG_FILE!" if exist "%TEMP%\LenovoFanFix.log" set "LOG_FILE=%TEMP%\LenovoFanFix.log"
set OUTPUT_WIDTH=80
set OUTPUT_HEIGHT=25

if not exist "%LOG_FILE%" (
    echo ERROR: Log file %LOG_FILE% not found. Run Fan-Service.bat first or provide a log file path as argument.
    pause
    exit /b 1
)

echo ========================================
echo Lenovo FanFix - Real-Time Log Visualizer
echo ========================================
echo Reading from: !LOG_FILE!
echo Press Ctrl+C to stop monitoring
echo ========================================
echo.

:: Read and process log file
set /a line_count=0
set /a temp_sum=0
set /a fan_on_count=0
set /a fan_off_count=0
set /a high_temp_count=0
set /a low_temp_count=0

:read_loop
for /f "skip=2 tokens=1,2 delims==" %%l in ("%LOG_FILE%") do (
    set line=%%l
    
    :: Skip empty lines or header lines
    if "!line!" equ "" goto :eof
    if "!line!" equ "==========================================" goto :eof
    if "!line!" equ "Lenovo Y530 FanFix Service Log" goto :eof
    if "!line!" equ "Started at:" goto :eof
    if "!line!" equ "Configuration:" goto :eof
    
    set /a line_count+=1
    
    :: Extract state, temp, fan from log entry (format: date time state=X, temp=Y°C, fan=Z%)
    for %%~a in ("!line!") do (
        set curstate=%%~a
        set curtemp=%%~a
        set curfan=%%~a
    )
    
    :: Parse values - extract numeric parts only
    set /a state=!curstate: ~0,1!/
    set temp=!curtemp: =/  : Remove °C suffix (everything before the last character)
    set fan=!curfan: %=/   : Remove % prefix
    
    :: Update counters
    if "!state!" equ "9" (
        set /a fan_on_count+=1
    ) else if "!state!" equ "0" (
        set /a fan_off_count+=1
    )
    
    if !temp! geq 80 (
        set /a high_temp_count+=1
    ) else if !temp! lss 55 (
        set /a low_temp_count+=1
    )
    
    goto :eof
)

:: Calculate percentages and averages
set /a total_entries=%line_count%
if !total_entries! equ 0 (
    echo No data collected yet. Waiting for FanFix service to run...
    timeout /t 5 >nul
    goto :read_loop
)

set /a fan_on_pct=[!fan_on_count!*100/!total_entries!]
set /a fan_off_pct=[!fan_off_count!*100/!total_entries!]
set /a avg_temp=0
if !line_count! gtr 0 (
    for %%l in (%LOG_FILE%) do (
        set line=%%l
        if "!line!" equ "" goto :eof
        if "!line!" equ "==========================================" goto :eof
        if "!line!" equ "Lenovo Y530 FanFix Service Log" goto :eof
        if "!line!" equ "Started at:" goto :eof
        if "!line!" equ "Configuration:" goto :eof
        
        for %%~a in ("!line!") do set curtemp=%%~a
        set temp=!curtemp: =/  : Remove °C suffix (everything before the last character)
        set /a temp_sum+=!temp/
    )
    set /a avg_temp=[!temp_sum!/!line_count!]
)

echo ========================================
echo REAL-TIME ANALYSIS (Last 100 entries)
echo ========================================
echo.

:: Display ASCII bar chart for fan state
set /a bar_width=40
set /a on_bar=!fan_on_pct!*bar_width/100
set /a off_bar=!fan_off_pct!*bar_width/100

echo Fan State Distribution:
echo [!on_bar%*] ON (fans running)  !fan_on_pct%!
echo [!off_bar%*] OFF (fans stopped)  !fan_off_pct%!
echo.

:: Display temperature distribution
set /a high_temp_bar=[!high_temp_count!*bar_width/100]
set /a low_temp_bar=[!low_temp_count!*bar_width/100]

echo Temperature Distribution:
echo [!high_temp_bar%*] High Temp (>=80°C)  !high_temp_pct%!
echo [!low_temp_bar%*] Low Temp (<55°C)    !low_temp_pct%!
echo.

:: Display temperature trend over time
set /a recent_entries=10
for %%l in (%LOG_FILE%) do (
    set line=%%l
    if "!line!" equ "" goto :eof
    if "!line!" equ "==========================================" goto :eof
    if "!line!" equ "Lenovo Y530 FanFix Service Log" goto :eof
    if "!line!" equ "Started at:" goto :eof
    if "!line!" equ "Configuration:" goto :eof
    
    set /a line_count+=1
    for %%~a in ("!line!") do set curtemp=%%~a
    set temp=!curtemp: =/  : Remove °C suffix (everything before the last character)
    
    if !line_count%100% leq 90 (
        echo [!temp!]°C
    ) else if !line_count%100% lss 50 (
        echo   [!temp!]°C
    ) else if !line_count%100% equ 50 (
        echo     [!temp!]°C
    ) else if !line_count%100% gtr 90 (
        echo       [!temp!]°C
    )
)

echo.
echo ========================================
echo SUMMARY
echo ========================================
echo Total entries analyzed: %total_entries%
echo Average temperature: %.1f°C
echo Fan ON count: !fan_on_count%! (%fan_on_pct%!)
echo Fan OFF count: !fan_off_count%! (%fan_off_pct%!)
echo High temp events (>=80°C): !high_temp_count%!
echo Low temp events (<55°C): !low_temp_count%!
echo.

goto :eof
