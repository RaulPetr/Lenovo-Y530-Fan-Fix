#!/usr/bin/env python3
"""Lenovo FanFix Log Visualizer

Displays real-time log analysis with ASCII charts.
Usage: fan_fix_visualizer.py [log_file]

If no argument provided, reads from %TEMP%\LenovoFanFix.log
"""

import os
import sys


def parse_log_entry(line):
    """Parse a single log entry line."""
    # Expected format: 12/13/2026 14:30:00, state=0, temp=67, fan=0
    
    parts = line.split(',')
    if len(parts) < 4:
        return None
    
    try:
        # Extract date and time (first part before comma)
        date_time = parts[0].strip()
        
        # Extract state value - format is "state=X"
        state_part = parts[1]
        if '=' in state_part:
            state = int(state_part.split('=')[1])
        else:
            return None
        
        # Extract temperature - format is "temp=Y" 
        temp_part = parts[2]
        if '=' in temp_part:
            temp_str = temp_part.split('=')[1]
        else:
            return None
            
        temp_str = temp_str.replace('°C', '').replace('\u00b0C', '')
        temp = float(temp_str) if temp_str and temp_str.strip() else 0
        
        # Extract fan speed - format is "fan=Z"
        fan_part = parts[3]
        if '=' in fan_part:
            fan_speed = int(fan_part.split('=')[1])
        else:
            return None
        
        return {
            'date_time': date_time,
            'state': state,
            'temp': temp,
            'fan_speed': fan_speed
        }
    except (ValueError, IndexError):
        return None


def visualize_log(log_file):
    """Read and display log file analysis."""
    
    # Check if file exists
    if not os.path.exists(log_file):
        print(f"ERROR: Log file {log_file} not found.")
        sys.exit(1)
    
    # Read log file with error handling for encoding issues
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
    except UnicodeDecodeError:
        print(f"WARNING: Log file may have encoding issues. Trying alternative encoding...")
        with open(log_file, 'r', encoding='latin-1') as f:
            lines = f.readlines()
    except IOError as e:
        print(f"ERROR: Could not read log file: {e}")
        sys.exit(1)
    
    # Parse entries and calculate statistics
    entries = []
    for line in lines:
        line = line.strip()
        
        # Skip empty lines or header lines
        if line == '' or line.startswith('========================================'):
            continue
        
        parsed = parse_log_entry(line)
        if parsed:
            entries.append(parsed)
    
    total_entries = len(entries)
    
    if total_entries == 0:
        print("No valid data collected. Waiting for FanFix service to run...")
        input("Press Enter to exit...")
        return
    
    # Calculate statistics
    fan_on_count = sum(1 for e in entries if e['state'] == 9)
    fan_off_count = sum(1 for e in entries if e['state'] == 0)
    
    high_temp_count = sum(1 for e in entries if e['temp'] >= 80)
    low_temp_count = sum(1 for e in entries if e['temp'] < 55)
    
    temp_sum = sum(e['temp'] for e in entries)
    avg_temp = temp_sum / total_entries
    
    # Calculate percentages
    fan_on_pct = (fan_on_count / total_entries) * 100
    fan_off_pct = (fan_off_count / total_entries) * 100
    
    print("=" * 80)
    print("REAL-TIME ANALYSIS")
    print("=" * 80)
    print()
    
    # Display ASCII bar chart for fan state
    bar_width = 40
    on_bar_len = int(fan_on_pct * bar_width / 100)
    off_bar_len = int(fan_off_pct * bar_width / 100)
    
    print("Fan State Distribution:")
    print(f"[{'#' * on_bar_len}{' ' * (bar_width - on_bar_len)}] ON (fans running)  {fan_on_pct:.1f}%")
    print(f"[{'#' * off_bar_len}{' ' * (bar_width - off_bar_len)}] OFF (fans stopped)  {fan_off_pct:.1f}%")
    print()
    
    # Display temperature distribution
    high_temp_bar_len = int((high_temp_count / total_entries) * bar_width)
    low_temp_bar_len = int((low_temp_count / total_entries) * bar_width)
    
    print("Temperature Distribution:")
    print(f"[{'#' * high_temp_bar_len}{' ' * (bar_width - high_temp_bar_len)}] High Temp  {high_temp_count}/{total_entries}")
    print(f"[{'#' * low_temp_bar_len}{' ' * (bar_width - low_temp_bar_len)}] Low Temp     {low_temp_count}/{total_entries}")
    print()
    
    # Display temperature trend over time
    print("Temperature Trend:")
    for i, entry in enumerate(entries):
        if i < 10:
            print(f"  [{i+1}] {entry['date_time']} - {entry['temp']:.1f}")
    
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Total entries analyzed: {total_entries}")
    print(f"Average temperature: {avg_temp:.1f}°C")
    print(f"Fan ON count: {fan_on_count} ({fan_on_pct:.1f}%)")
    print(f"Fan OFF count: {fan_off_count} ({fan_off_pct:.1f}%)")
    print(f"High temp events (>=80°C): {high_temp_count}")
    print(f"Low temp events (<55°C): {low_temp_count}")
    print()


def main():
    """Main entry point."""
    
    # Get log file from command line argument if provided
    if len(sys.argv) > 1:
        LOG_FILE = sys.argv[1]
    else:
        # Default to temp directory (Windows style)
        TEMP_DIR = os.environ.get('TEMP', '%TEMP%')
        LOG_FILE = os.path.join(TEMP_DIR, 'LenovoFanFix.log')
    
    print("=" * 80)
    print("Lenovo FanFix - Real-Time Log Visualizer")
    print("=" * 80)
    print(f"Reading from: {LOG_FILE}")
    print()
    
    visualize_log(LOG_FILE)


if __name__ == '__main__':
    main()
