"""
Integrated Energy Simulator
Simulates hour-by-hour energy balance between solar, battery, grid, and EV charging
"""

import pandas as pd
import numpy as np
from typing import Optional
from datetime import datetime, timedelta
from dataclasses import dataclass


@dataclass
class EnergyBalanceResult:
    """Result of energy balance simulation"""
    hourly_data: pd.DataFrame
    total_solar_used: float  # kWh
    total_battery_charged: float  # kWh
    total_battery_discharged: float  # kWh
    total_grid_used: float  # kWh
    total_ev_charged: float  # kWh
    solar_self_consumption: float  # Fraction (0-1)
    trip_feasible: bool
    feasibility_message: str


class EnergySimulator:
    """Simulate energy balance over time"""
    
    def __init__(self,
                 battery_capacity_kwh: Optional[float] = None,
                 battery_round_trip_eff: float = 0.90,
                 battery_max_dod: float = 0.90,
                 battery_initial_soc: float = 0.50,
                 charger_power_kw: float = 7.2,
                 charger_efficiency: float = 0.93):
        """
        Initialize energy simulator
        
        Args:
            battery_capacity_kwh: Battery capacity (None if no battery)
            battery_round_trip_eff: Battery round-trip efficiency
            battery_max_dod: Maximum depth of discharge (0.9 = 90%)
            battery_initial_soc: Initial state of charge (0.0 to 1.0)
            charger_power_kw: EV charger power rating
            charger_efficiency: Charger efficiency
        """
        self.battery_capacity_kwh = battery_capacity_kwh
        self.battery_round_trip_eff = battery_round_trip_eff
        self.battery_max_dod = battery_max_dod
        self.battery_initial_soc = battery_initial_soc
        self.charger_power_kw = charger_power_kw
        self.charger_efficiency = charger_efficiency
        
    def simulate(self,
                solar_data: pd.DataFrame,
                ev_energy_needed_kwh: float,
                trip_departure_time: Optional[datetime] = None,
                trip_duration_hours: Optional[float] = None) -> EnergyBalanceResult:
        """
        Simulate energy balance over time
        
        Args:
            solar_data: DataFrame with columns: time, energy_kwh, power_watts
            ev_energy_needed_kwh: Total energy needed for EV trip/charging
            trip_departure_time: When the trip starts (EV consumes energy)
            trip_duration_hours: How long the trip takes
            
        Returns:
            EnergyBalanceResult with detailed simulation results
        """
        # Initialize result dataframe
        result = solar_data.copy()
        result['battery_soc'] = self.battery_initial_soc
        result['battery_energy_kwh'] = 0.0
        result['battery_charged_kwh'] = 0.0
        result['battery_discharged_kwh'] = 0.0
        result['ev_charging_kwh'] = 0.0
        result['solar_to_ev_kwh'] = 0.0
        result['solar_to_battery_kwh'] = 0.0
        result['solar_wasted_kwh'] = 0.0
        result['grid_used_kwh'] = 0.0
        result['ev_driving_kwh'] = 0.0
        
        # Track cumulative EV energy
        ev_energy_charged = 0.0
        
        # Simulate hour by hour
        for i in range(len(result)):
            hour_data = result.iloc[i]
            solar_available = hour_data['energy_kwh']
            current_soc = result.loc[result.index[i], 'battery_soc']
            
            # Calculate battery energy available
            battery_energy_available = (
                self.battery_capacity_kwh * current_soc * self.battery_max_dod
                if self.battery_capacity_kwh else 0.0
            )
            
            # Determine if EV is driving or charging
            hour_time = hour_data['time']
            is_driving = False
            if trip_departure_time:
                # Normalize datetimes to avoid timezone comparison errors
                from src.utils.datetime_utils import normalize_datetime
                trip_departure_naive = normalize_datetime(trip_departure_time)
                hour_time_naive = normalize_datetime(hour_time)
                
                if trip_duration_hours:
                    trip_end = trip_departure_naive + timedelta(hours=trip_duration_hours)
                    is_driving = trip_departure_naive <= hour_time_naive <= trip_end
                else:
                    is_driving = hour_time_naive >= trip_departure_naive
            
            if is_driving:
                # EV is consuming energy (simplified: assume constant consumption)
                # This is a simplified model - actual consumption would vary
                result.loc[result.index[i], 'ev_driving_kwh'] = 0.0  # Track separately if needed
                continue
            
            # EV charging logic
            ev_energy_still_needed = max(0, ev_energy_needed_kwh - ev_energy_charged)
            
            # Limit charging power by charger capacity (kWh per hour)
            max_charge_per_hour = self.charger_power_kw * 1.0  # kW * 1 hour = kWh
            
            if ev_energy_still_needed > 0:
                # Priority 1: Use solar directly (limited by charger capacity)
                solar_needed_raw = ev_energy_still_needed / self.charger_efficiency
                solar_needed = min(solar_needed_raw, max_charge_per_hour / self.charger_efficiency)
                solar_for_ev = min(solar_available, solar_needed)
                solar_remaining = solar_available - solar_for_ev
                
                # Priority 2: Use battery if solar insufficient (limited by charger capacity)
                remaining_need_after_solar = solar_needed - solar_for_ev
                if remaining_need_after_solar > 0:
                    battery_for_ev = min(battery_energy_available, remaining_need_after_solar)
                    battery_energy_available -= battery_for_ev
                    current_soc -= battery_for_ev / (self.battery_capacity_kwh * self.battery_max_dod) if self.battery_capacity_kwh else 0
                else:
                    battery_for_ev = 0.0
                
                # Priority 3: Use grid if still needed (limited by charger capacity)
                ev_total_energy = solar_for_ev + battery_for_ev
                remaining_need_after_battery = solar_needed - ev_total_energy
                if remaining_need_after_battery > 0:
                    grid_for_ev = min(remaining_need_after_battery, max_charge_per_hour / self.charger_efficiency - ev_total_energy)
                else:
                    grid_for_ev = 0.0
                
                # Actual energy stored in EV (after charger efficiency)
                # Limit by charger capacity
                total_input = solar_for_ev + battery_for_ev + grid_for_ev
                total_input = min(total_input, max_charge_per_hour / self.charger_efficiency)
                ev_charged_this_hour = total_input * self.charger_efficiency
                ev_energy_charged += ev_charged_this_hour
                
                result.loc[result.index[i], 'solar_to_ev_kwh'] = solar_for_ev
                result.loc[result.index[i], 'battery_discharged_kwh'] = battery_for_ev
                result.loc[result.index[i], 'grid_used_kwh'] = grid_for_ev
                result.loc[result.index[i], 'ev_charging_kwh'] = ev_charged_this_hour
                
                solar_remaining -= solar_for_ev
            else:
                solar_remaining = solar_available
                result.loc[result.index[i], 'solar_to_ev_kwh'] = 0.0
                result.loc[result.index[i], 'ev_charging_kwh'] = 0.0
            
            # Battery charging from excess solar
            if self.battery_capacity_kwh and solar_remaining > 0:
                battery_space_available = (
                    self.battery_capacity_kwh * self.battery_max_dod * (1.0 - current_soc)
                )
                battery_charge_needed = min(solar_remaining, battery_space_available / self.battery_round_trip_eff)
                
                # Energy stored in battery (after round-trip efficiency)
                battery_energy_stored = battery_charge_needed * self.battery_round_trip_eff
                current_soc += battery_energy_stored / (self.battery_capacity_kwh * self.battery_max_dod)
                current_soc = min(current_soc, 1.0)  # Cap at 100%
                
                result.loc[result.index[i], 'solar_to_battery_kwh'] = battery_charge_needed
                result.loc[result.index[i], 'battery_charged_kwh'] = battery_energy_stored
                
                solar_remaining -= battery_charge_needed
            else:
                result.loc[result.index[i], 'solar_to_battery_kwh'] = 0.0
                result.loc[result.index[i], 'battery_charged_kwh'] = 0.0
            
            # Wasted solar (if any remaining)
            result.loc[result.index[i], 'solar_wasted_kwh'] = max(0, solar_remaining)
            
            # Update battery SOC for next hour
            if i < len(result) - 1:
                result.loc[result.index[i+1], 'battery_soc'] = current_soc
        
        # Calculate totals and metrics
        total_solar_used = result['solar_to_ev_kwh'].sum() + result['solar_to_battery_kwh'].sum()
        total_solar_generated = result['energy_kwh'].sum()
        solar_self_consumption = total_solar_used / total_solar_generated if total_solar_generated > 0 else 0.0
        
        total_battery_charged = result['battery_charged_kwh'].sum()
        total_battery_discharged = result['battery_discharged_kwh'].sum()
        total_grid_used = result['grid_used_kwh'].sum()
        total_ev_charged = result['ev_charging_kwh'].sum()
        
        # Feasibility check
        trip_feasible = total_ev_charged >= ev_energy_needed_kwh * 0.95  # 95% threshold
        if trip_feasible:
            feasibility_message = f"Trip is feasible. {total_ev_charged:.2f} kWh charged (needed: {ev_energy_needed_kwh:.2f} kWh)"
        else:
            shortfall = ev_energy_needed_kwh - total_ev_charged
            feasibility_message = f"Trip may not be fully feasible. Shortfall: {shortfall:.2f} kWh"
        
        return EnergyBalanceResult(
            hourly_data=result,
            total_solar_used=total_solar_used,
            total_battery_charged=total_battery_charged,
            total_battery_discharged=total_battery_discharged,
            total_grid_used=total_grid_used,
            total_ev_charged=total_ev_charged,
            solar_self_consumption=solar_self_consumption,
            trip_feasible=trip_feasible,
            feasibility_message=feasibility_message
        )

