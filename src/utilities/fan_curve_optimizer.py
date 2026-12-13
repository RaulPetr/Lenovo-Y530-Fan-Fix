#!/usr/bin/env python3
"""
Lenovo FanFix - Fan Curve Optimizer

This module provides tools to analyze fan behavior and optimize the fan curve
for better cooling performance while minimizing noise and power consumption.
"""

import subprocess
import time
import json
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple
from collections import deque
import statistics


@dataclass
class FanReading:
    """Represents a single fan reading from ec-probe.exe."""
    timestamp: float
    state: int  # 0 = OFF, 9 = ON (auto)
    temperature: int  # CPU temperature in °C
    fan_speed: int  # Fan speed percentage (0-255)


class FanCurveOptimizer:
    """
    Analyzes and optimizes the fan curve for Lenovo Y530.
    
    Features:
    - Real-time monitoring of fan behavior
    - Temperature trend analysis
    - Optimal threshold calculation
    - Hysteresis management
    - Performance metrics tracking
    """
    
    def __init__(self, temp_threshold: int = 80, min_temp_to_off: int = 55):
        """
        Initialize the FanCurveOptimizer.
        
        Args:
            temp_threshold: Temperature above which fans should turn ON (°C)
            min_temp_to_off: Temperature below which fans can be OFF (°C)
        """
        self.temp_threshold = temp_threshold
        self.min_temp_to_off = min_temp_to_off
        
        # Data storage for analysis
        self.readings: deque = deque(maxlen=1000)  # Keep last 1000 readings
        self.state_changes: List[Tuple[float, int, int]] = []  # (timestamp, old_state, new_state)
        
        # Metrics tracking
        self.total_readings = 0
        self.fan_on_count = 0
        self.fan_off_count = 0
        self.high_temp_events = 0
        self.low_temp_events = 0
        
    def read_fan_status(self) -> Optional[FanReading]:
        """
        Read current fan status using ec-probe.exe.
        
        Returns:
            FanReading object with current sensor data, or None if reading fails
        """
        try:
            # Read CPU state (0x9 = ON/auto mode)
            result = subprocess.run(
                ['ec-probe.exe', 'read', '171'],
                capture_output=True, text=True, timeout=5
            )
            state = int(result.stdout.strip()) if result.returncode == 0 else 0
            
            # Read CPU temperature (0x56)
            result = subprocess.run(
                ['ec-probe.exe', 'read', '0x56'],
                capture_output=True, text=True, timeout=5
            )
            temp = int(result.stdout.strip(), 16) if result.returncode == 0 else 0
            
            # Read fan speed (0xfe)
            result = subprocess.run(
                ['ec-probe.exe', 'read', '0xfe'],
                capture_output=True, text=True, timeout=5
            )
            fan_speed = int(result.stdout.strip(), 16) if result.returncode == 0 else 0
            
            return FanReading(
                timestamp=time.time(),
                state=state,
                temperature=temp,
                fan_speed=fan_speed
            )
        except Exception as e:
            print(f"Error reading fan status: {e}")
            return None
    
    def analyze_temperature_trend(self, readings: List[FanReading]) -> Dict[str, float]:
        """
        Analyze temperature trends to detect patterns.
        
        Returns:
            Dictionary with trend analysis results
        """
        if len(readings) < 10:
            return {"trend": "insufficient_data", "avg_temp": self._calculate_avg_temp(readings)}
        
        # Sort by timestamp
        sorted_readings = sorted(readings, key=lambda r: r.timestamp)
        
        # Calculate rolling averages and trends
        window_size = 10
        
        temperatures = [r.temperature for r in sorted_readings]
        
        # Calculate moving average
        moving_avg = []
        for i in range(len(temperatures)):
            start = max(0, i - window_size + 1)
            window = temperatures[start:i+1]
            moving_avg.append(statistics.mean(window))
        
        # Detect trend (increasing or decreasing)
        recent_temps = temperatures[-window_size:]
        early_temps = temperatures[:window_size//2]
        
        if len(recent_temps) > 0 and len(early_temps) > 0:
            temp_diff = statistics.mean(recent_temps) - statistics.mean(early_temps)
            
            if temp_diff > 1.0:
                trend = "increasing"
            elif temp_diff < -1.0:
                trend = "decreasing"
            else:
                trend = "stable"
        else:
            trend = "insufficient_data"
        
        return {
            "trend": trend,
            "avg_temp": self._calculate_avg_temp(readings),
            "max_temp": max(temperatures) if temperatures else 0,
            "min_temp": min(temperatures) if temperatures else 0
        }
    
    def optimize_thresholds(self, readings: List[FanReading]) -> Tuple[int, int]:
        """
        Calculate optimal temperature thresholds based on historical data.
        
        Uses statistical analysis to find thresholds that minimize fan activity
        while maintaining adequate cooling.
        
        Returns:
            Tuple of (optimal_temp_threshold, min_temp_to_off)
        """
        if len(readings) < 50:
            return self.temp_threshold, self.min_temp_to_off
        
        # Get unique temperatures and their frequencies
        temp_counts = {}
        for reading in readings:
            temp_counts[reading.temperature] = temp_counts.get(reading.temperature, 0) + 1
        
        # Sort by temperature
        sorted_temps = sorted(temp_counts.items())
        
        # Find optimal thresholds using percentile analysis
        total_readings = len(readings)
        
        # Calculate percentiles
        p50_idx = int(total_readings * 0.5)  # Median
        p90_idx = int(total_readings * 0.9)  # 90th percentile
        
        temp_at_p50 = sorted_temps[p50_idx][0] if p50_idx < len(sorted_temps) else sorted_temps[-1][0]
        temp_at_p90 = sorted_temps[p90_idx][0] if p90_idx < len(sorted_temps) else sorted_temps[-1][0]
        
        # Optimal threshold: around 85th percentile (when most users would expect fans to run)
        optimal_threshold = int(temp_at_p90 * 0.9 + temp_at_p50 * 0.1)
        min_temp_to_off = int(optimal_threshold - 20)
        
        return max(30, optimal_threshold), max(10, min_temp_to_off)
    
    def calculate_hysteresis_delay(self, readings: List[FanReading]) -> int:
        """
        Calculate optimal hysteresis delay to prevent rapid on/off cycling.
        
        Analyzes the time between state changes and recommends an appropriate delay.
        
        Returns:
            Recommended hysteresis delay in seconds
        """
        if len(self.state_changes) < 10:
            return 10  # Default safe value
        
        # Calculate inter-arrival times between state changes
        intervals = []
        for i in range(1, len(self.state_changes)):
            time_diff = self.state_changes[i][0] - self.state_changes[i-1][0]
            if time_diff > 0:
                intervals.append(time_diff)
        
        if not intervals:
            return 10
        
        # Analyze interval distribution
        mean_interval = statistics.mean(intervals)
        median_interval = statistics.median(intervals)
        
        # Recommend delay based on analysis
        # If many rapid cycles, increase hysteresis
        if len(intervals) > 20 and statistics.stdev(intervals) < 5:
            return max(15, int(mean_interval * 0.8))
        else:
            return max(10, int(mean_interval * 0.7))
    
    def run_monitoring_loop(self, duration_seconds: float = 3600):
        """
        Run the fan monitoring loop for a specified duration.
        
        Args:
            duration_seconds: How long to monitor (in seconds)
        """
        print(f"Starting fan curve optimization analysis...")
        print(f"Monitoring for {duration_seconds/60:.1f} minutes")
        print("-" * 50)
        
        start_time = time.time()
        
        while time.time() - start_time < duration_seconds:
            reading = self.read_fan_status()
            
            if reading is None:
                continue
            
            # Record state change
            if self.state_changes and reading.state != self.state_changes[-1][1]:
                old_state, new_state = self.state_changes.pop(), reading.state
                self.state_changes.append((reading.timestamp, old_state, new_state))
            
            # Update metrics
            self.total_readings += 1
            if reading.state == 9:
                self.fan_on_count += 1
            else:
                self.fan_off_count += 1
            
            # Check temperature thresholds
            if reading.temperature >= 80:
                self.high_temp_events += 1
            elif reading.temperature < 55:
                self.low_temp_events += 1
            
            # Progress output
            elapsed = time.time() - start_time
            if elapsed % 60 == 0 or elapsed < 10:
                print(f"[{elapsed:.0f}s] Temp={reading.temperature}°C "
                      f"Fan={'ON' if reading.state else 'OFF'} "
                      f"Speed={reading.fan_speed}%")
            
            time.sleep(5)
        
        self._print_summary()
    
    def _calculate_avg_temp(self, readings: List[FanReading]) -> float:
        """Calculate average temperature from readings."""
        if not readings:
            return 0.0
        temps = [r.temperature for r in readings]
        return statistics.mean(temps)
    
    def _print_summary(self):
        """Print analysis summary to console."""
        print("-" * 50)
        print("ANALYSIS COMPLETE")
        print("-" * 50)
        
        trend = self.analyze_temperature_trend(list(self.readings))
        print(f"\nTemperature Analysis:")
        print(f"  Trend: {trend['trend']}")
        print(f"  Average: {trend['avg_temp']:.1f}°C")
        print(f"  Max: {trend['max_temp']}°C")
        print(f"  Min: {trend['min_temp']}°C")
        
        print(f"\nFan Activity:")
        print(f"  Total readings: {self.total_readings}")
        print(f"  Fan ON count: {self.fan_on_count} ({100*self.fan_on_count/self.total_readings:.1f}%)")
        print(f"  Fan OFF count: {self.fan_off_count} ({100*self.fan_off_count/self.total_readings:.1f}%)")
        
        print(f"\nTemperature Events:")
        print(f"  High temp (>=80°C): {self.high_temp_events}")
        print(f"  Low temp (<55°C): {self.low_temp_events}")
        
        # Print recommendations
        if self.total_readings >= 100:
            optimal_threshold, min_off = self.optimize_thresholds(list(self.readings))
            hysteresis = self.calculate_hysteresis_delay(list(self.state_changes))
            
            print(f"\nRecommendations:")
            print(f"  Optimal temp threshold: {optimal_threshold}°C")
            print(f"  Min temp to OFF: {min_off}°C")
            print(f"  Recommended hysteresis delay: {hysteresis}s")


def main():
    """Main entry point for command-line usage."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Lenovo FanFix - Fan Curve Optimizer'
    )
    parser.add_argument('--duration', type=int, default=3600,
                       help='Monitoring duration in seconds (default: 3600)')
    parser.add_argument('--threshold', type=int, default=80,
                       help='Temperature threshold for fan ON (default: 80)')
    parser.add_argument('--min-off', type=int, default=55,
                       help='Minimum temperature for fan OFF (default: 55)')
    
    args = parser.parse_args()
    
    optimizer = FanCurveOptimizer(temp_threshold=args.threshold, min_temp_to_off=args.min_off)
    optimizer.run_monitoring_loop(duration_seconds=args.duration)


if __name__ == '__main__':
    main()
