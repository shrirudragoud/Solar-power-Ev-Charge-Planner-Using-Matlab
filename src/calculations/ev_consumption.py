"""
EV Energy Consumption Calculator
Based on mathematical models from Solar_EV_Charging_Math_and_Technical_Analysis.md
"""

from typing import Optional
from dataclasses import dataclass
import numpy as np


@dataclass
class TripEnergyResult:
    """Result of trip energy calculation"""
    total_energy_kwh: float
    base_energy_kwh: float
    speed_factor: float
    terrain_factor: float
    temperature_factor: float
    regen_energy_kwh: float
    net_energy_kwh: float
    distance_km: float
    elevation_gain_m: Optional[float] = None
    elevation_loss_m: Optional[float] = None


class EVConsumptionCalculator:
    """Calculate EV energy consumption for trips"""
    
    def __init__(self):
        # Default values
        self.drive_efficiency = 0.87  # 87% drive efficiency
        self.regen_efficiency = 0.65  # 65% regenerative braking efficiency
        self.optimal_temperature = 22.0  # Optimal temperature (°C)
        self.temp_coefficient = 0.01  # 1% per °C deviation
        self.vehicle_mass_kg = 1800  # Typical EV mass (can be overridden)
        
    def calculate_trip_energy(self,
                             distance_km: float,
                             base_consumption_kwh_per_km: float,
                             average_speed_kmh: Optional[float] = None,
                             elevation_gain_m: Optional[float] = None,
                             elevation_loss_m: Optional[float] = None,
                             temperature_c: Optional[float] = None,
                             driving_type: str = "mixed") -> TripEnergyResult:
        """
        Calculate total energy consumption for a trip
        
        Args:
            distance_km: Trip distance in kilometers
            base_consumption_kwh_per_km: Base consumption rate (kWh/km)
            average_speed_kmh: Average speed (km/h), optional
            elevation_gain_m: Total elevation gain (meters), optional
            elevation_loss_m: Total elevation loss (meters), optional
            temperature_c: Ambient temperature (°C), optional
            driving_type: "city", "highway", or "mixed" (affects regen)
            
        Returns:
            TripEnergyResult object with detailed breakdown
        """
        # Base energy consumption
        base_energy = distance_km * base_consumption_kwh_per_km
        
        # Speed factor
        if average_speed_kmh is not None:
            speed_factor = self._calculate_speed_factor(average_speed_kmh)
        else:
            speed_factor = 1.0  # No adjustment
        
        # Terrain factor
        terrain_factor, terrain_energy = self._calculate_terrain_factor(
            distance_km, elevation_gain_m, elevation_loss_m
        )
        
        # Temperature factor
        if temperature_c is not None:
            temp_factor = self._calculate_temperature_factor(temperature_c)
        else:
            temp_factor = 1.0
        
        # Total consumption before regen
        total_consumption = base_energy * speed_factor * temp_factor + terrain_energy
        
        # Regenerative braking recovery
        regen_energy = self._calculate_regen_energy(
            total_consumption, driving_type
        )
        
        # Net energy (after regen)
        net_energy = total_consumption - regen_energy
        
        return TripEnergyResult(
            total_energy_kwh=total_consumption,
            base_energy_kwh=base_energy,
            speed_factor=speed_factor,
            terrain_factor=terrain_factor,
            temperature_factor=temp_factor,
            regen_energy_kwh=regen_energy,
            net_energy_kwh=net_energy,
            distance_km=distance_km,
            elevation_gain_m=elevation_gain_m,
            elevation_loss_m=elevation_loss_m
        )
    
    def _calculate_speed_factor(self, speed_kmh: float) -> float:
        """
        Calculate speed factor (air resistance increases quadratically with speed)
        
        Args:
            speed_kmh: Average speed in km/h
            
        Returns:
            Speed factor (multiplier for consumption)
        """
        # Reference speed (most efficient)
        v_ref = 50.0  # km/h
        
        # Drag factor
        alpha_drag = 0.15
        
        # F_speed = 1 + (v / v_ref)² × α_drag
        if speed_kmh <= 0:
            return 1.0
        
        factor = 1.0 + ((speed_kmh / v_ref) ** 2) * alpha_drag
        
        # Clamp to reasonable range
        return np.clip(factor, 0.8, 2.0)
    
    def _calculate_terrain_factor(self,
                                  distance_km: float,
                                  elevation_gain_m: Optional[float],
                                  elevation_loss_m: Optional[float]) -> tuple:
        """
        Calculate terrain factor and additional energy from elevation changes
        
        Args:
            distance_km: Trip distance
            elevation_gain_m: Elevation gain in meters
            elevation_loss_m: Elevation loss in meters
            
        Returns:
            Tuple of (terrain_factor, additional_energy_kwh)
        """
        if elevation_gain_m is None:
            elevation_gain_m = 0
        if elevation_loss_m is None:
            elevation_loss_m = 0
        
        # Energy needed for elevation gain
        # E = m × g × Δh / η_drive
        g = 9.81  # m/s²
        energy_gain_joules = self.vehicle_mass_kg * g * elevation_gain_m / self.drive_efficiency
        
        # Energy recovered from elevation loss (regenerative braking)
        energy_loss_joules = self.vehicle_mass_kg * g * elevation_loss_m * self.regen_efficiency
        
        # Net elevation energy (convert J to kWh)
        net_elevation_energy_kwh = (energy_gain_joules - energy_loss_joules) / 3_600_000
        
        # Terrain factor (additional consumption per km)
        if distance_km > 0:
            terrain_factor = 1.0 + (net_elevation_energy_kwh / (distance_km * 0.18))  # Assuming base 0.18 kWh/km
        else:
            terrain_factor = 1.0
        
        return terrain_factor, max(0, net_elevation_energy_kwh)
    
    def _calculate_temperature_factor(self, temperature_c: float) -> float:
        """
        Calculate temperature factor (cold weather reduces efficiency)
        
        Args:
            temperature_c: Ambient temperature (°C)
            
        Returns:
            Temperature factor (multiplier for consumption)
        """
        # F_temp = 1 - α × (T_optimal - T_actual) for T < T_optimal
        temp_diff = self.optimal_temperature - temperature_c
        
        if temp_diff > 0:  # Colder than optimal
            factor = 1.0 + self.temp_coefficient * temp_diff
        else:  # Warmer than optimal (less impact, but AC load)
            factor = 1.0 + 0.005 * abs(temp_diff)  # Smaller coefficient for heat
        
        # Clamp to reasonable range
        return np.clip(factor, 0.7, 1.4)
    
    def _calculate_regen_energy(self,
                               total_consumption_kwh: float,
                               driving_type: str) -> float:
        """
        Calculate energy recovered from regenerative braking
        
        Args:
            total_consumption_kwh: Total energy consumption
            driving_type: "city", "highway", or "mixed"
            
        Returns:
            Energy recovered in kWh
        """
        # Fraction of energy that can be recovered through braking
        if driving_type.lower() == "city":
            braking_fraction = 0.15  # More stop-and-go in city
        elif driving_type.lower() == "highway":
            braking_fraction = 0.05  # Less braking on highway
        else:  # mixed
            braking_fraction = 0.10
        
        # Energy recovered = braking energy × regen efficiency
        regen_energy = total_consumption_kwh * braking_fraction * self.regen_efficiency
        
        return regen_energy
    
    def calculate_charging_time(self,
                               energy_needed_kwh: float,
                               charger_power_kw: float,
                               current_soc: float,
                               battery_capacity_kwh: float,
                               charger_efficiency: float = 0.93) -> float:
        """
        Calculate time needed to charge EV
        
        Args:
            energy_needed_kwh: Energy needed in kWh
            charger_power_kw: Charger power rating in kW
            current_soc: Current state of charge (0.0 to 1.0)
            battery_capacity_kwh: Total battery capacity in kWh
            charger_efficiency: Charger efficiency (default 93%)
            
        Returns:
            Charging time in hours
        """
        # Available capacity
        available_capacity = battery_capacity_kwh * (1.0 - current_soc)
        
        # Energy that can actually be stored
        energy_to_charge = min(energy_needed_kwh, available_capacity)
        
        # Account for charger efficiency (energy from grid/inverter needed)
        energy_required = energy_to_charge / charger_efficiency
        
        # Time to charge (accounting for variable charging rates - simplified)
        # Assuming constant power for simplicity
        charging_time_hours = energy_required / charger_power_kw
        
        return charging_time_hours


# Convenience function
def calculate_trip_energy(distance_km: float,
                          consumption_kwh_per_km: float,
                          **kwargs) -> TripEnergyResult:
    """
    Convenience function to calculate trip energy
    
    Args:
        distance_km: Trip distance
        consumption_kwh_per_km: Base consumption rate
        **kwargs: Additional arguments for EVConsumptionCalculator.calculate_trip_energy
        
    Returns:
        TripEnergyResult object
    """
    calculator = EVConsumptionCalculator()
    return calculator.calculate_trip_energy(distance_km, consumption_kwh_per_km, **kwargs)

