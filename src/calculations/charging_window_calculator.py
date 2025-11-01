"""
Charging Window Calculator
Calculates energy available in the time window before departure
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Tuple
from dataclasses import dataclass


@dataclass
class ChargingWindowResult:
    """Result of charging window analysis"""
    available_hours: float
    solar_available_in_window: float  # kWh available from solar during charging window
    battery_energy_available: float  # kWh available from battery
    grid_needed: float  # kWh needed from grid
    solar_sufficient: bool  # Can solar alone charge the EV?
    total_energy_available: float  # Total energy from all sources
    efficiency_breakdown: dict  # Efficiency at each step


class ChargingWindowCalculator:
    """Calculate energy available in charging window before departure"""
    
    def __init__(self):
        self.charger_efficiency = 0.93  # 93% charger efficiency
    
    def calculate_charging_window(self,
                                 current_time: datetime,
                                 departure_time: datetime,
                                 solar_data: pd.DataFrame,
                                 energy_needed_kwh: float,
                                 battery_capacity_kwh: Optional[float] = None,
                                 battery_current_soc: float = 0.5,
                                 battery_round_trip_eff: float = 0.90,
                                 battery_max_dod: float = 0.90) -> ChargingWindowResult:
        """
        Calculate energy available in the charging window
        
        Args:
            current_time: Current time (when charging can start)
            departure_time: When trip starts (charging must be done by)
            solar_data: DataFrame with hourly solar generation (columns: time, energy_kwh)
            energy_needed_kwh: Energy needed to charge EV
            battery_capacity_kwh: Battery storage capacity (None if no battery)
            battery_current_soc: Current battery state of charge (0.0 to 1.0)
            battery_round_trip_eff: Battery round-trip efficiency
            battery_max_dod: Maximum depth of discharge
            
        Returns:
            ChargingWindowResult with detailed breakdown
        """
        # CRITICAL: Normalize ALL datetimes to naive (no timezone) FIRST
        # This prevents all "can't compare offset-naive and offset-aware datetimes" errors
        from src.utils.datetime_utils import normalize_datetime, normalize_datetime_series
        
        # Normalize input datetimes using centralized utility
        current_time_naive = normalize_datetime(current_time)
        departure_time_naive = normalize_datetime(departure_time)
        
        # Calculate available time (now safe to compare)
        try:
            if departure_time_naive <= current_time_naive:
                available_hours = 0
            else:
                time_delta = departure_time_naive - current_time_naive
                available_hours = time_delta.total_seconds() / 3600.0
        except Exception as e:
            # If still error, force both to UTC and retry
            import pytz
            if current_time_naive.tzinfo is None and departure_time_naive.tzinfo is None:
                available_hours = 0  # Both naive, but comparison failed
            else:
                # Force normalize again
                current_time_naive = make_naive(current_time)
                departure_time_naive = make_naive(departure_time)
                if departure_time_naive <= current_time_naive:
                    available_hours = 0
                else:
                    time_delta = departure_time_naive - current_time_naive
                    available_hours = time_delta.total_seconds() / 3600.0
        
        # Normalize solar_data['time'] column BEFORE any operations
        # Create a copy to avoid modifying original
        solar_data_work = solar_data.copy()
        
        # Convert and normalize the time column using centralized utility
        try:
            solar_times = pd.to_datetime(solar_data_work['time'])
            # Use centralized normalization function
            solar_times = normalize_datetime_series(solar_times)
            # Update the working DataFrame with normalized times
            solar_data_work['time'] = solar_times
        except Exception as e:
            # Fallback: convert each time individually
            normalized_times = []
            for time_val in solar_data['time']:
                try:
                    normalized_times.append(normalize_datetime(time_val))
                except:
                    normalized_times.append(time_val)
            solar_data_work['time'] = pd.to_datetime(normalized_times)
            solar_times = solar_data_work['time']
        
        # Extract hours for comparison
        try:
            if isinstance(solar_times, pd.DatetimeIndex):
                solar_data_hours = pd.Series(solar_times.hour, index=solar_data_work.index)
            else:
                solar_data_hours = solar_times.dt.hour
        except Exception:
            # Manual extraction
            solar_data_hours = pd.Series([pd.Timestamp(ts).hour for ts in solar_times], index=solar_data_work.index)
        
        # Filter solar data to charging window
        # Strategy: For multi-day windows, use daily average * days
        # For single day, filter by hour range within that day
        if len(solar_data_work) > 0:
            # Calculate daily average from solar data
            daily_total = solar_data_work['energy_kwh'].sum()
            
            if available_hours >= 24:
                # Multi-day window: use daily average multiplied by number of days
                days_in_window = available_hours / 24.0
                solar_available_in_window = daily_total * days_in_window
            else:
                # Single day or less: filter by hour range
                current_hour = current_time_naive.hour if hasattr(current_time_naive, 'hour') else 0
                departure_hour = departure_time_naive.hour if hasattr(departure_time_naive, 'hour') else 23
                
                if current_hour <= departure_hour:
                    # Same day window (e.g., 8 AM to 6 PM)
                    mask = (solar_data_hours >= current_hour) & (solar_data_hours <= departure_hour)
                else:
                    # Overnight window (e.g., 8 PM to 8 AM next day)
                    mask = (solar_data_hours >= current_hour) | (solar_data_hours <= departure_hour)
                
                window_solar_data = solar_data_work[mask].copy()
                solar_available_in_window = window_solar_data['energy_kwh'].sum() if len(window_solar_data) > 0 else 0.0
                
                # If no data found or very little (e.g., all night hours), use proportional calculation
                if solar_available_in_window == 0 or (solar_available_in_window < daily_total * 0.1 and available_hours > 6):
                    # Use proportional amount based on available hours
                    solar_available_in_window = daily_total * (available_hours / 24.0)
        else:
            solar_available_in_window = 0.0
        
        # Calculate battery energy available
        if battery_capacity_kwh and battery_capacity_kwh > 0:
            # Energy that can be discharged from battery
            battery_usable = battery_capacity_kwh * battery_current_soc * battery_max_dod
            battery_energy_available = battery_usable * battery_round_trip_eff  # Account for discharge efficiency
        else:
            battery_energy_available = 0.0
        
        # Account for charger efficiency (energy losses during charging)
        # Energy needed at charger input = Energy stored in EV / charger efficiency
        energy_needed_at_charger = energy_needed_kwh / self.charger_efficiency
        
        # Total energy available (solar + battery)
        total_energy_available = solar_available_in_window + battery_energy_available
        
        # Grid energy needed
        if total_energy_available >= energy_needed_at_charger:
            grid_needed = 0.0
            solar_sufficient = True
        else:
            grid_needed = energy_needed_at_charger - total_energy_available
            solar_sufficient = False
        
        # Calculate efficiency breakdown
        efficiency_breakdown = self._calculate_efficiency_breakdown(
            solar_available_in_window,
            battery_energy_available,
            grid_needed,
            energy_needed_kwh,
            energy_needed_at_charger
        )
        
        return ChargingWindowResult(
            available_hours=available_hours,
            solar_available_in_window=solar_available_in_window,
            battery_energy_available=battery_energy_available,
            grid_needed=grid_needed,
            solar_sufficient=solar_sufficient,
            total_energy_available=total_energy_available,
            efficiency_breakdown=efficiency_breakdown
        )
    
    def _calculate_efficiency_breakdown(self,
                                       solar_available: float,
                                       battery_available: float,
                                       grid_needed: float,
                                       energy_in_ev: float,
                                       energy_at_charger: float) -> dict:
        """
        Calculate efficiency at each step of energy flow
        
        Returns:
            Dictionary with efficiency metrics
        """
        # Overall efficiency (energy in EV / total energy from sources)
        total_source_energy = solar_available + battery_available + grid_needed
        overall_efficiency = (energy_in_ev / total_source_energy * 100) if total_source_energy > 0 else 0
        
        # Solar efficiency (accounting for charger efficiency)
        solar_to_ev = (solar_available * self.charger_efficiency) if solar_available > 0 else 0
        solar_efficiency = (solar_to_ev / solar_available * 100) if solar_available > 0 else 0
        
        # Battery efficiency (round-trip + charger)
        battery_to_ev = (battery_available * self.charger_efficiency) if battery_available > 0 else 0
        battery_efficiency = (battery_to_ev / battery_available * 100) if battery_available > 0 else 0
        
        # Grid efficiency (charger only)
        grid_to_ev = (grid_needed * self.charger_efficiency) if grid_needed > 0 else 0
        grid_efficiency = (grid_to_ev / grid_needed * 100) if grid_needed > 0 else 0
        
        # Energy loss
        total_loss = total_source_energy - energy_in_ev
        loss_percentage = (total_loss / total_source_energy * 100) if total_source_energy > 0 else 0
        
        return {
            'overall_efficiency': overall_efficiency,
            'solar_efficiency': solar_efficiency,
            'battery_efficiency': battery_efficiency,
            'grid_efficiency': grid_efficiency,
            'total_loss_kwh': total_loss,
            'loss_percentage': loss_percentage,
            'solar_to_ev': solar_to_ev,
            'battery_to_ev': battery_to_ev,
            'grid_to_ev': grid_to_ev
        }


# Convenience function
def calculate_charging_window(current_time: datetime,
                            departure_time: datetime,
                            solar_data: pd.DataFrame,
                            energy_needed_kwh: float,
                            **kwargs) -> ChargingWindowResult:
    """
    Convenience function to calculate charging window
    
    Args:
        current_time: When charging can start
        departure_time: When trip starts
        solar_data: Hourly solar generation data
        energy_needed_kwh: Energy needed
        **kwargs: Additional arguments for ChargingWindowCalculator.calculate_charging_window
        
    Returns:
        ChargingWindowResult
    """
    calculator = ChargingWindowCalculator()
    return calculator.calculate_charging_window(
        current_time, departure_time, solar_data, energy_needed_kwh, **kwargs
    )

