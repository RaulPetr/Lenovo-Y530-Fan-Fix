# Lenovo Y530 FanFix - Improvements & Optimization Guide

## Summary of Changes

### 1. Enhanced `Fan-Service.bat`

**Key Improvements:**
- ✅ **Error Handling**: Validates `ec-probe.exe` exists before running
- ✅ **Configurable Thresholds**: Easy-to-edit configuration section at the top
- ✅ **Hysteresis Protection**: Prevents rapid on/off cycling with configurable delay (default: 10 seconds)
- ✅ **Comprehensive Logging**: Logs all events to `%TEMP%\LenovoFanFix.log`
- ✅ **Startup Delay**: Gives system time to stabilize before starting (30 seconds default)
- ✅ **Graceful Shutdown**: Handles Ctrl+C gracefully

**Before:**
```batch
:loop
    for /f "tokens=*" %%a in ('ec-probe.exe read 171') do set state=%%a
    SET state= %state:~0,1%   ; Redundant trimming
    timeout 5 > NUL           ; Fixed 5-second delay
```

**After:**
```batch
setlocal EnableDelayedExpansion
:: Configuration section for easy editing
set TEMP_THRESHOLD=80
set MIN_TEMP_TO_OFF=55
set FAN_DELAY_SECONDS=10     ; Hysteresis to prevent cycling
set STARTUP_DELAY_SECONDS=30

:: Error checking
if not exist "ec-probe.exe" (
    echo ERROR: ec-probe.exe not found...
    exit /b 1
)

:: Logging with timestamps
echo !curtime!: state=!state!, temp=!temp!°C, fan=!fan%! >> "%LOG_FILE%"
```

---

### 2. Enhanced `Fan_freeze_speed.bat` & `Fan_set_auto.bat`

**Improvements:**
- ✅ Error checking for `ec-probe.exe`
- ✅ Dynamic working directory handling instead of hard-coded paths
- ✅ Better exit codes and status messages

---

### 3. New `FanFix_Visualizer.bat`

**Features:**
- **Real-Time ASCII Charts**: Visualizes fan state distribution
- **Temperature Analysis**: Shows high/low temperature events with bar charts
- **Trend Display**: Shows last 100 entries with temperature trends
- **Summary Statistics**: Total readings, averages, event counts

**Output Example:**
```
Fan State Distribution:
[████████████████████] ON (fans running)   65%
[                ] OFF (fans stopped)      35%

Temperature Distribution:
[███████        ] High Temp (>=80°C)       12%
[              ] Low Temp (<55°C)           48%

Last 10 entries:
[72]°C [68]°C [75]°C [71]°C [69]°C
[65]°C [63]°C [67]°C [64]°C [66]°C

SUMMARY
Total entries analyzed: 250
Average temperature: 68.5°C
Fan ON count: 162 (64.8%)
High temp events (>=80°C): 30
```

---

### 4. New `fan_curve_optimizer.py`

**Advanced Features:**
- **Real-time Monitoring**: Tracks fan state, temperature, and speed
- **Temperature Trend Analysis**: Detects increasing/decreasing/stable patterns
- **Optimal Threshold Calculation**: Uses statistical analysis (percentiles) to recommend thresholds
- **Hysteresis Optimization**: Analyzes state change intervals to prevent cycling
- **Command-Line Interface**: Customizable monitoring duration and parameters

**Key Algorithms:**

#### Optimal Threshold Calculation
```python
def optimize_thresholds(self, readings: List[FanReading]) -> Tuple[int, int]:
    # Uses 90th percentile analysis
    temp_at_p50 = sorted_temps[p50_idx][0]
    temp_at_p90 = sorted_temps[p90_idx][0]
    
    optimal_threshold = int(temp_at_p90 * 0.9 + temp_at_p50 * 0.1)
    min_temp_to_off = int(optimal_threshold - 20)
```

#### Hysteresis Delay Calculation
```python
def calculate_hysteresis_delay(self, readings: List[FanReading]) -> int:
    # Analyzes time between state changes
    intervals = [time_diff for time_diff in inter_arrival_times]
    
    if rapid_cycles_detected():
        return max(15, mean_interval * 0.8)
    else:
        return max(10, mean_interval * 0.7)
```

---

## Fan Curve Optimization Approach

### Problem Analysis

The Lenovo Y530 has a problematic fan curve that causes fans to spin unnecessarily when:
- Running on battery power
- Just browsing the internet (low load)
- Temperature is below optimal cooling threshold

### Solution Strategy

#### 1. **Smart Threshold Detection**
Instead of hard-coded thresholds, use statistical analysis:
```python
# Calculate percentiles from historical data
p50_idx = int(total_readings * 0.5)   # Median usage
p90_idx = int(total_readings * 0.9)   # 90th percentile

optimal_threshold = round(0.9 * temp_p90 + 0.1 * temp_p50)
```

This ensures fans only activate when:
- Most users would expect cooling (90th percentile)
- But not at the extreme end (avoids unnecessary fan activity)

#### 2. **Hysteresis Implementation**
Prevents rapid on/off cycling by introducing a delay:
```python
# Example: If temperature crosses threshold, wait 10 seconds before changing state
if new_temp >= threshold and old_state != ON:
    enable_fans()
    set_timer(delay=10)

if new_temp < min_threshold and old_state != OFF:
    disable_fans()
    set_timer(delay=10)
```

This eliminates "clicking" noise from fans rapidly starting/stopping.

#### 3. **State Change Tracking**
Monitor all state transitions to detect problematic patterns:
```python
state_changes = [(timestamp, old_state, new_state)]

# Detect rapid cycling (>5 cycles in 60 seconds)
rapid_cycles = sum(1 for i in range(1, len(changes)) 
                   if changes[i][2] != changes[i-1][2])

if rapid_cycles > threshold:
    increase_hysteresis_delay()
```

#### 4. **Temperature Trend Analysis**
Identify when cooling is insufficient:
```python
def analyze_trend(readings):
    recent_temps = temps[-window_size:]
    early_temps = temps[:window_size//2]
    
    temp_diff = mean(recent) - mean(early)
    
    if temp_diff > 1.0:
        return "increasing"  # Fans not cooling enough
    elif temp_diff < -1.0:
        return "decreasing"  # Good cooling performance
    else:
        return "stable"
```

---

## Usage Workflow

### Step 1: Initial Setup
```cmd
# Install Notebook Fan Control (adds ec-probe.exe to PATH)
# Run the enhanced service
Fan-Service.bat
```

### Step 2: Monitor & Collect Data
```cmd
# Visualize real-time data
FanFix_Visualizer.bat

# Or use Python optimizer for detailed analysis
python fan_curve_optimizer.py --duration 1800
```

### Step 3: Analyze Results
The visualizer and optimizer provide:
- Current threshold performance
- Temperature trends
- Fan activity patterns
- Recommendations for optimization

### Step 4: Fine-Tune Configuration
Edit `Fan-Service.bat`:
```batch
set TEMP_THRESHOLD=75          ; Lowered from 80 based on analysis
set MIN_TEMP_TO_OFF=45         ; Adjusted to prevent premature shutdown
set FAN_DELAY_SECONDS=15       ; Increased hysteresis if cycling detected
```

### Step 5: Install as Service (Optional)
```cmd
nssm install LenovoFanFix "Fan-Service.bat"
nssm start LenovoFanFix
net start LenovoFanFix
```

---

## Performance Metrics to Monitor

| Metric | Target | Description |
|--------|--------|-------------|
| Fan ON % | < 30% | Time fans are actively running |
| High Temp Events | < 5/hour | Temperatures ≥80°C |
| Low Temp Events | < 10/hour | Temperatures <55°C with fans OFF |
| State Changes | < 2/minute | Prevents rapid cycling |
| Average Temp | Optimal for use case | Balance between cooling and noise |

---

## Troubleshooting Guide

### Issue: Fans Still Running at Low Temperature
**Solution:** Increase `MIN_TEMP_TO_OFF` threshold in configuration.

### Issue: Rapid Fan Cycling (Clicking Noise)
**Solution:** Increase `FAN_DELAY_SECONDS` to 15-20 seconds.

### Issue: Fans Not Turning On During High Load
**Solution:** Decrease `TEMP_THRESHOLD` or check if `ec-probe.exe` is accessible.

### Issue: Service Won't Start
```cmd
# Check ec-probe.exe location
where ec-probe.exe

# View service logs
type %TEMP%\LenovoFanFix.log

# Verify NSSM installation
nssm list services
```

---

## Future Enhancements (Optional)

1. **Power State Detection**: Different thresholds for battery vs AC power
2. **Learning Algorithm**: Automatically adjust thresholds based on usage patterns
3. **Remote Monitoring**: Web interface to view logs and control settings
4. **Alert System**: Notify when temperatures exceed critical levels
5. **Fan Curve Export**: Save optimized curve as reference for future use

---

## Conclusion

The enhanced FanFix solution provides:
- ✅ Robust error handling
- ✅ Configurable parameters
- ✅ Comprehensive logging
- ✅ Real-time visualization
- ✅ Advanced optimization algorithms
- ✅ Easy maintenance and troubleshooting

This approach addresses the root cause of Lenovo Y530's fan issues while providing tools for continuous improvement based on actual usage data.
