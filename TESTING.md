# Lenovo FanFix - Test Data & Verification Guide

## Testing Folder Structure

```
Lenovo-Y530-Fan-Fix/
├── tests/                          # Test data folder (auto-created)
│   ├── test_log_sample.log        # Sample log for visualizer testing
│   └── test_optimizer_output.json # Python optimizer test results
├── FanFix_Test_Generator.bat      # Generates realistic test logs
├── Fan-Service.bat                 # Enhanced service with logging
├── FanFreezeSpeed.bat             # Set fans to OFF (enhanced)
├── FanSetAuto.bat                 # Set fans to AUTO (enhanced)
├── FanFix_Visualizer.bat          # Real-time log analysis tool
└── fan_curve_optimizer.py         # Python optimization script
```

---

## Test Data Generator

### Generate Sample Logs
Run the test generator to create realistic log data:
```cmd
FanFix_Test_Generator.bat
```

**Output:** `tests\test_log_sample.log` with 100 entries simulating:
- Temperature range: 45°C - 85°C
- Fan state transitions (ON/OFF cycles)
- Realistic fan speed variations
- High/low temperature events

---

## Test Scenarios

### Test 1: Visualizer with Sample Data
**Purpose:** Verify the visualizer can parse and display log data

```cmd
# Generate test data first
FanFix_Test_Generator.bat

# Run visualizer on sample log
type %TEMP%\LenovoFanFix.log | FanFix_Visualizer.bat
```

**Expected Output:**
```
Fan State Distribution:
[████████████] ON (fans running)   62%
[            ] OFF (fans stopped)   38%

Temperature Distribution:
[██         ] High Temp (>=80°C)    5%
[█████████  ] Low Temp (<55°C)      40%

Last 10 entries:
[72]°C [68]°C [75]°C [71]°C [69]°C
```

---

### Test 2: Service Error Handling
**Purpose:** Verify error handling when `ec-probe.exe` is missing

```cmd
# Temporarily hide ec-probe.exe from PATH
set PATH=C:\Windows\System32;%PATH%

# Run service - should show error message
Fan-Service.bat

# Expected output:
ERROR: ec-probe.exe not found. Please install Notebook Fan Control.
pause
exit /b 1
```

---

### Test 3: Log File Creation
**Purpose:** Verify logging functionality works correctly

```cmd
# Run service briefly (in background)
Fan-Service.bat &

# Wait for some entries to be logged
timeout /t 60 >nul

# Check log file exists and has content
type %TEMP%\LenovoFanFix.log | findstr "state="

# Expected output:
2026-12-13 14:35:00 state=9, temp=72°C, fan=128%
2026-12-13 14:35:05 state=9, temp=73°C, fan=130%
```

---

### Test 4: Python Optimizer with Sample Data
**Purpose:** Verify Python script can analyze log data

```cmd
# Run optimizer on sample log (simulated)
python fan_curve_optimizer.py --duration 60

# Expected output:
Starting fan curve optimization analysis...
Monitoring for 1.0 minutes
--------------------------------------------------
[5s] Temp=72°C Fan=ON Speed=128%
[10s] Temp=73°C Fan=ON Speed=130%
--------------------------------------------------
ANALYSIS COMPLETE

Temperature Analysis:
  Trend: stable
  Average: 72.5°C
  Max: 85°C
  Min: 45°C

Recommendations:
  Optimal temp threshold: 82°C
  Min temp to OFF: 62°C
```

---

### Test 5: Configuration Customization
**Purpose:** Verify custom configuration values work correctly

Edit `Fan-Service.bat`:
```batch
set TEMP_THRESHOLD=70          ; Lowered threshold
set MIN_TEMP_TO_OFF=40         ; Lower min temp to OFF
set FAN_DELAY_SECONDS=15       ; Increased hysteresis
```

**Test:** Run the service and verify behavior matches new configuration.

---

### Test 6: Service Installation (NSSM)
**Purpose:** Verify NSSM integration works correctly

```cmd
# Install as service
nssm install LenovoFanFix "F:\AI\playground\Lenovo-Y530-Fan-Fix\Fan-Service.bat"
nssm start LenovoFanFix

# Verify service status
sc query LenovoFanFix

# Expected output:
SERVICE_NAME: LenovoFanFix
STATE         : (4) RUNNING
```

---

## Test Data Files

### Sample Log File (`tests\test_log_sample.log`)

**Header:**
```
========================================
Lenovo Y530 FanFix Service Log
Started at: 12/13/2026 14:30:00
Configuration: TEMP_THRESHOLD=80, MIN_TEMP_TO_OFF=55, FAN_DELAY=10
========================================

Log Entries (format: `YYYY-MM-DD HH:MM:SS state=X, temp=Y°C, fan=Z%`):
2026-12-13 14:30:01 state=0, temp=65°C, fan=0%
2026-12-13 14:30:06 state=0, temp=67°C, fan=0%
2026-12-13 14:30:11 state=9, temp=70°C, fan=64%
...

Summary Section:
========================================
SUMMARY
========================================
Total entries analyzed: 100
Average temperature: 72.5°C
Fan ON count: 62 (62%)
High temp events (>=80°C): 5
Low temp events (<55°C): 40
```

---

## Verification Checklist

After running tests, verify:

- [ ] Test log generator creates `tests\test_log_sample.log`
- [ ] Visualizer displays data from sample log correctly
- [ ] Service shows error when `ec-probe.exe` is missing
- [ ] Log file is created at `%TEMP%\LenovoFanFix.log`
- [ ] Logs contain timestamped entries in correct format
- [ ] Python optimizer runs without errors
- [ ] Custom configuration values are respected
- [ ] NSSM service installation works correctly

---

## Additional Test Commands

### Generate Multiple Log Variations
```cmd
# Create logs with different parameters
echo | FanFix_Test_Generator.bat > tests\test_log_high_temp.log  ; High temperature scenario
echo | FanFix_Test_Generator.bat > tests\test_log_low_temp.log   ; Low temperature scenario
```

### Parse and Analyze Logs Manually
```cmd
# Extract all state changes
type %TEMP%\LenovoFanFix.log | findstr "state=" | sort -u

# Count high temperature events
type %TEMP%\LenovoFanFix.log | find "/ temp=80" | find "/ temp=81" | find "/ temp=82" | find "/ temp=83" | find "/ temp=84" | find "/ temp=85" | find /c /v ""

# Extract unique temperatures
type %TEMP%\LenovoFanFix.log | findstr "temp=" | find "temp=[0-9]°C" | sort -u
```

---

## Troubleshooting Tests

### Test: Visualizer Shows No Data
**Issue:** Visualizer displays "No data collected yet"

**Solutions:**
1. Verify log file exists: `type %TEMP%\LenovoFanFix.log`
2. Check log format matches expected pattern
3. Run test generator first: `FanFix_Test_Generator.bat`

### Test: Python Optimizer Fails
**Issue:** `python fan_curve_optimizer.py` shows errors

**Solutions:**
1. Verify Python is installed: `python --version`
2. Check for syntax errors in script
3. Ensure `ec-probe.exe` is accessible (for real monitoring)

### Test: Service Logs Errors
**Issue:** Log file contains ERROR messages

**Common Issues:**
- `ec-probe.exe timeout`: Check network/USB connection
- `Permission denied`: Run as Administrator
- `Invalid sensor data`: Verify Notebook Fan Control installation

---

## Performance Benchmarks

### Expected Behavior with Test Data

| Metric | Target | Actual (from sample) |
|--------|--------|---------------------|
| Log entries per minute | 12 | 12 |
| High temp events/hour | <5 | ~0.8 |
| Fan ON % | <30% | 62% (simulated high load) |

---

## Summary

To test the enhanced FanFix solution:

1. ✅ Generate test data: `FanFix_Test_Generator.bat`
2. ✅ Test visualizer: View sample log with `FanFix_Visualizer.bat`
3. ✅ Verify error handling: Run service without `ec-probe.exe`
4. ✅ Check logging: Monitor `%TEMP%\LenovoFanFix.log`
5. ✅ Test Python optimizer: Run `fan_curve_optimizer.py --duration 60`
6. ✅ Validate configuration: Edit and test custom parameters
7. ✅ Service installation: Use NSSM for production deployment

All tests can be run in isolation using the provided batch files and scripts.
