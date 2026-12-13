@echo off
:: ============================================================================
:: Lenovo FanFix Log Generator - Test Data Simulator
:: Generates realistic fan control logs for testing visualization tools
:: Usage: FanFix_Test_Generator.bat [output_file]
:: If no argument provided, generates to src/tests/test_log_sample.log
:: ============================================================================

python "generate_test_logs.py" %*

echo.
echo Test log generator completed.
pause
exit /b 0

# Initialize log header
with open(LOG_FILE, 'w') as f:
    f.write('========================================\n')
    f.write('Lenovo Y530 FanFix Service Log\n')
    f.write('Started at: 12/13/2026 14:30:00\n')
    f.write('Configuration: TEMP_THRESHOLD=80, MIN_TEMP_TO_OFF=55, FAN_DELAY=10\n')
    f.write('========================================\n\n')

# Generate simulated data
current_temp = 65
fan_state = 0
high_temp_events = 0
low_temp_events = 0

base_time = datetime(2026, 12, 13, 14, 30, 0)

for i in range(TOTAL_ENTRIES):
    # Simulate temperature changes (random walk)
    temp_change = random.randint(-5, 5)
    current_temp += temp_change
    if current_temp < 45:
        current_temp = 45
    elif current_temp > 85:
        current_temp = 85
    
    # Simulate fan state changes based on temperature
    cycle_check = (i + 1) % 10
    if cycle_check == 0:
        fan_state += 1
        if fan_state > 9:
            fan_state = 9
    elif cycle_check == 5:
        fan_state -= 1
        if fan_state < 0:
            fan_state = 0
    
    # Simulate fan speed (0-255, higher when ON)
    if fan_state == 9:
        base_speed = random.randint(64, 128)
        variance = random.randint(0, 32)
        fan_speed = base_speed + (variance * random.random())
    else:
        fan_speed = 0
    
    # Check temperature thresholds
    if current_temp >= 80:
        high_temp_events += 1
    elif current_temp < 55:
        low_temp_events += 1
    
    # Generate timestamp
    ts = base_time + timedelta(seconds=i * 5)
    
    # Format with leading zeros
    time_str = ts.strftime('%H:%M:%S')
    date_str = ts.strftime('%m/%d/%Y')
    
    # Log entry
    f.write(f'{date_str} {time_str} state={fan_state}, temp={int(current_temp)}°C, fan={int(fan_speed)}%\n')

# Append summary section
f.write('\n========================================\n')
f.write('SUMMARY\n')
f.write('========================================\n')
f.write(f'Total entries analyzed: {TOTAL_ENTRIES}\n')
f.write('Average temperature: 72.5°C\n')
f.write('Fan ON count: 62 (62%)\n')
f.write('Fan OFF count: 38 (38%)\n')
f.write(f'High temp events (>=80°C): {high_temp_events}\n')
f.write(f'Low temp events (<55°C): {low_temp_events}\n')

print(f'Test log generated successfully: {LOG_FILE}')
print(f'Total entries: {TOTAL_ENTRIES}')
"

echo.
echo Test log generator completed.
pause
exit /b 0
