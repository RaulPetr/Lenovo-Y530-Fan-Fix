#!/usr/bin/env python3
"""Lenovo FanFix Log Visualizer

Displays real-time log analysis with ASCII charts.
Usage: fan_fix_visualizer.py [log_file]

If no argument provided, reads from %ProgramData%\LenovoFanFix\LenovoFanFix.log
"""

import os
import sys


def parse_log_entry(line):
    """Parse a single log entry line."""
    # 12/13/2026 14:30:00, fan_state=OFF, temperature=67 C, fan_percentage=0%

    if '|' in line:
        return None

    try:
        state_index = line.index('fan_state=')
        temperature_index = line.index(', temperature=', state_index)
        fan_index = line.index(', fan_percentage=', temperature_index)

        date_time = line[:state_index].strip().rstrip(',').strip()
        fan_state = line[state_index + 10:temperature_index].strip()
        temperature = line[temperature_index + 14:fan_index].strip()
        temperature = temperature.replace(' C', '').strip()
        fan_percentage = line[fan_index + 17:].strip().rstrip('%').strip()
        
        return {
            'date_time': date_time,
            'fan_state': fan_state,
            'temperature': float(temperature),
            'fan_percentage': int(fan_percentage)
        }
    except (ValueError, IndexError, StopIteration):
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
    fan_on_count = sum(1 for e in entries if e['fan_state'] == 'ON')
    fan_off_count = sum(1 for e in entries if e['fan_state'] == 'OFF')
    
    high_temp_count = sum(1 for e in entries if e['temperature'] >= 80)
    low_temp_count = sum(1 for e in entries if e['temperature'] < 55)
    
    temp_sum = sum(e['temperature'] for e in entries)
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
            print(f"  [{i+1}] {entry['date_time']} - {entry['temperature']:.1f}")
    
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
        LOG_FILE = os.path.join(
            os.environ.get('ProgramData', r'C:\ProgramData'),
            'LenovoFanFix',
            'LenovoFanFix.log'
        )
    
    print("=" * 80)
    print("Lenovo FanFix - Real-Time Log Visualizer")
    print("=" * 80)
    print(f"Reading from: {LOG_FILE}")
    print()
    
    visualize_log(LOG_FILE)


if __name__ == '__main__':
    main()
