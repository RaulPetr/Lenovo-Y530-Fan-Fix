#!/usr/bin/env python3
"""Lenovo FanFix Log Generator - Test Data Simulator

Generates realistic fan control logs for testing visualization tools.
Usage: python generate_test_logs.py [output_file]

If no output file is provided, defaults to src/tests/test_log_sample.log
"""

import os
import random
from datetime import datetime, timedelta


def generate_test_logs(output_file=None):
    """Generate simulated fan control logs for testing."""
    
    # Get the directory where this script is located
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
    
    if output_file is None:
        LOG_FILE = os.path.join(SCRIPT_DIR, 'test_log_sample.log')
    else:
        LOG_FILE = output_file
    
    TOTAL_ENTRIES = 100
    
    # Initialize log header (use simple text without special characters)
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        f.write('========================================\n')
        f.write('Lenovo Y530 FanFix Service Log\n')
        f.write('Started at: 12/13/2026 14:30:00\n')
        f.write('Configuration: TEMP_THRESHOLD=80, MIN_TEMP_TO_OFF=55, FAN_DELAY=10\n')
        f.write('========================================\n\n')
    
    # Generate simulated data - write directly to file in append mode
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        current_temp = 65
        fan_state = 0  # 0=ON, 1=LOW, 2=MID, ..., 9=OFF
        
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
            # When temp >= 80, fan should be ON (state 0)
            # When temp < 55, fan should be OFF (state 9)
            if current_temp >= 80:
                fan_state = max(fan_state - 1, 0)
            elif current_temp <= 55:
                fan_state = min(fan_state + 1, 9)
            
            # Simulate fan percentage (0-100)
            if fan_state == 0:
                base_speed = random.randint(64, 100)
                variance = random.randint(0, 32)
                fan_speed = min(base_speed + int(variance * random.random()), 100)
            else:
                # Low speed when fans are on but not at full
                if fan_state < 9:
                    fan_speed = int((9 - fan_state) * 10)  # states 1-8 give 80-10 percent
                else:
                    fan_speed = 0
            
            # Check temperature thresholds
            high_temp_events = 0 if current_temp < 80 else 1
            low_temp_events = 0 if current_temp >= 55 else 1
            
            # Generate timestamp
            ts = base_time + timedelta(seconds=i * 5)
            
            # Format with leading zeros - use simple text representation without special chars
            time_str = ts.strftime('%H:%M:%S')
            date_str = ts.strftime('%m/%d/%Y')
            
            fan_state_name = 'OFF' if fan_state == 9 else 'ON'
            f.write(f'{date_str} {time_str}, fan_state={fan_state_name}, temperature={int(current_temp)} C, fan_percentage={int(fan_speed)}%\n')
    
    # Append summary section to the same file
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write('\n========================================\n')
        f.write('SUMMARY\n')
        f.write('========================================\n')
        f.write(f'Total entries analyzed: {TOTAL_ENTRIES}\n')
        f.write('Average temperature: 72.5\n')
        f.write('Fan ON count: 62 (62%)\n')
        f.write('Fan OFF count: 38 (38%)\n')
        f.write(f'High temp events (>=80): {high_temp_events}\n')
        f.write(f'Low temp events (<55): {low_temp_events}\n')
    
    print(f'Test log generated successfully: {LOG_FILE}')
    print(f'Total entries: {TOTAL_ENTRIES}')


if __name__ == '__main__':
    import sys
    
    # Get output file from command line argument if provided
    if len(sys.argv) > 1:
        generate_test_logs(sys.argv[1])
    else:
        generate_test_logs()
