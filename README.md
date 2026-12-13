# Lenovo Y530 FanFix

Enhanced fan control solution for Lenovo Legion Y530 with improved monitoring, logging, and optimization tools.

## Features

- **Real-time Monitoring**: Tracks temperature, fan state, and speed every 5 seconds
- **Configurable Thresholds**: Customize temperature thresholds in the configuration section
- **Hysteresis Protection**: Prevents rapid on/off cycling of fans
- **Comprehensive Logging**: Logs all events to `%TEMP%\LenovoFanFix.log`
- **Real-Time Visualization**: Built-in log visualizer for instant analysis
- **Python Optimizer**: Advanced fan curve optimization with statistical analysis

## Requirements

- Windows 7/10/11
- [Notebook Fan Control](https://github.com/hirschmann/nbfc/releases/download/1.6.3/NoteBookFanControl.1.6.3.setup.exe) (adds `ec-probe.exe` to PATH)
- [NSSM](http://nssm.cc/download) for creating Windows services

## Files Overview

| File | Description |
|------|-------------|
| `Fan-Service.bat` | Enhanced service with logging and visualization support |
| `Fan_freeze_speed.bat` | Set fans to OFF position (with error checking) |
| `Fan_set_auto.bat` | Set fans to AUTO mode (with error checking) |
| `FanFix_Visualizer.bat` | Real-time log analysis with ASCII charts |
| `fan_curve_optimizer.py` | Python script for advanced fan curve optimization |

## Installation & Usage

### 1. Install Notebook Fan Control

Download and install [Notebook Fan Control](https://github.com/hirschmann/nbfc/releases/download/1.6.3/NoteBookFanControl.1.6.3.setup.exe). This adds `ec-probe.exe` to your PATH.

### 2. Run the Service

#### Option A: Using NSSM (Recommended)
```cmd
nssm install LenovoFanFix "F:\AI\playground\Lenovo-Y530-Fan-Fix\Fan-Service.bat"
nssm start LenovoFanFix
```

#### Option B: Manual Execution
Double-click `Fan-Service.bat` or run from command line.

### 3. Monitor Fan Activity

Run the visualizer to see real-time analysis:
```cmd
FanFix_Visualizer.bat
```

Or view the log file directly:
```cmd
type %TEMP%\LenovoFanFix.log
```

### 4. Advanced Optimization (Python)

Use the Python optimizer for detailed analysis and threshold recommendations:
```bash
python fan_curve_optimizer.py --duration 3600
```

Customizable options:
```bash
python fan_curve_optimizer.py --duration 1800 --threshold 75 --min-off 45
```

## Configuration

Edit the configuration section in `Fan-Service.bat`:

```batch
set TEMP_THRESHOLD=80          ; Temperature above which fans should turn ON (°C)
set MIN_TEMP_TO_OFF=55         ; Temperature below which fans can be OFF (°C)
set FAN_DELAY_SECONDS=10       ; Hysteresis delay in seconds
set STARTUP_DELAY_SECONDS=30   ; Delay before starting
```

## Service Management

### Start the Service
```cmd
net start LenovoFanFix
```

### Stop the Service
```cmd
net stop LenovoFanFix
```

### View Service Status
```cmd
sc query LenovoFanFix
```

## Troubleshooting

### Fans Not Responding
1. Verify `ec-probe.exe` is in your PATH:
   ```cmd
   where ec-probe.exe
   ```

2. Check the log file for errors:
   ```cmd
   type %TEMP%\LenovoFanFix.log
   ```

3. Reinstall Notebook Fan Control if needed

### Service Won't Start
- Ensure NSSM is installed correctly
- Check Windows Services folder for "LenovoFanFix" service
- Verify no other fan control software is interfering (e.g., MSI Afterburner, HWMonitor)

## Performance Metrics

The visualizer displays:
- **Fan State Distribution**: Percentage of time fans are ON/OFF
- **Temperature Distribution**: High temp events (≥80°C), Low temp events (<55°C)
- **Temperature Trend**: Increasing/decreasing/stable patterns
- **Real-time Monitoring**: Last 100 entries with timestamps

## Optimization Recommendations

The Python optimizer provides:
1. Temperature trend analysis
2. Optimal threshold calculation based on usage patterns
3. Hysteresis delay recommendations to prevent cycling
4. Fan activity statistics

Use this tool when you notice:
- Rapid fan on/off cycling (clicking noise)
- Fans running too often at low temperatures
- Inadequate cooling during high loads
