"""
Solar EV Charging Planner - Main Application
Integrates all modules to provide complete trip planning solution
"""

from datetime import date, datetime
from typing import Optional
import pandas as pd

try:
    from src.input.user_input import (
        UserConfiguration, SolarSystemInput, BatterySystemInput, 
        EVInput, LocationInput, TripInput
    )
    from src.models.ev_models import get_ev_specs
    from src.services.distance_api import DistanceCalculator
    from src.services.weather_api import WeatherService
    from src.calculations.solar_calculator import SolarCalculator
    from src.calculations.ev_consumption import EVConsumptionCalculator
    from src.calculations.energy_simulator import EnergySimulator
    from src.calculations.charging_window_calculator import ChargingWindowCalculator
    from src.calculations.charging_window_calculator import ChargingWindowCalculator
except ImportError:
    # Allow imports when run as module or from project root
    import sys
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, project_root)
    from src.input.user_input import (
        UserConfiguration, SolarSystemInput, BatterySystemInput, 
        EVInput, LocationInput, TripInput
    )
    from src.models.ev_models import get_ev_specs
    from src.services.distance_api import DistanceCalculator
    from src.services.weather_api import WeatherService
    from src.calculations.solar_calculator import SolarCalculator
    from src.calculations.ev_consumption import EVConsumptionCalculator
    from src.calculations.energy_simulator import EnergySimulator
    from src.calculations.charging_window_calculator import ChargingWindowCalculator


class SolarEVPlanner:
    """Main planner class that orchestrates all calculations"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the planner
        
        Args:
            config_path: Path to configuration file
        """
        self.weather_service = WeatherService()
        self.distance_calculator = DistanceCalculator(use_osrm=True)
        self.solar_calculator = SolarCalculator(config_path)
        self.ev_calculator = EVConsumptionCalculator()
        self.config_path = config_path
    
    def plan_trip(self, user_config: UserConfiguration) -> dict:
        """
        Main planning function - calculates complete trip plan
        
        Args:
            user_config: UserConfiguration object with all inputs
            
        Returns:
            Dictionary with complete planning results
        """
        # Validate inputs
        validation_errors = user_config.validate()
        if validation_errors:
            return {
                'success': False,
                'errors': validation_errors,
                'message': 'Input validation failed'
            }
        
        try:
            # Step 1: Get EV specifications
            ev_specs = get_ev_specs(user_config.ev.ev_model)
            battery_capacity = user_config.ev.battery_capacity_kwh or ev_specs['battery_capacity']
            efficiency = user_config.ev.efficiency_kwh_per_km or ev_specs['efficiency']
            
            # Step 2: Calculate route/distance
            route_info = None
            distance_km = user_config.trip.estimated_distance_km
            elevation_gain = None
            elevation_loss = None
            
            if distance_km is None:
                route_info = self.distance_calculator.calculate_route(
                    user_config.trip.origin_latitude,
                    user_config.trip.origin_longitude,
                    user_config.trip.destination_latitude,
                    user_config.trip.destination_longitude
                )
                distance_km = route_info.distance_km
                elevation_gain = route_info.elevation_gain
                elevation_loss = route_info.elevation_loss
                duration_hours = route_info.duration_hours
            else:
                duration_hours = user_config.trip.estimated_duration_hours
                if duration_hours and distance_km:
                    avg_speed = distance_km / duration_hours
                    user_config.trip.average_speed_kmh = avg_speed
            
            # Step 3: Calculate trip energy needs
            trip_energy_result = self.ev_calculator.calculate_trip_energy(
                distance_km=distance_km,
                base_consumption_kwh_per_km=efficiency,
                average_speed_kmh=user_config.trip.average_speed_kmh,
                elevation_gain_m=elevation_gain,
                elevation_loss_m=elevation_loss,
                temperature_c=None  # Could get from weather data
            )
            
            # Step 4: Get weather data for solar calculation
            calc_date = user_config.calculation_date or date.today()
            weather_data = self.weather_service.get_solar_data(
                latitude=user_config.home_location.latitude,
                longitude=user_config.home_location.longitude,
                start_date=calc_date,
                timezone=user_config.home_location.timezone or "auto"
            )
            
            # Step 5: Calculate solar generation
            solar_data = self.solar_calculator.calculate_solar_generation(
                weather_data=weather_data,
                num_panels=user_config.solar_system.num_panels,
                panel_wattage=user_config.solar_system.panel_wattage,
                panel_efficiency=user_config.solar_system.panel_efficiency,
                inverter_efficiency=user_config.solar_system.inverter_efficiency,
                tilt_angle=user_config.solar_system.tilt_angle,
                azimuth=user_config.solar_system.azimuth,
                latitude=user_config.home_location.latitude
            )
            
            # Step 6: Calculate charging window (time available before departure)
            from datetime import datetime, timedelta
            from src.utils.datetime_utils import normalize_datetime
            
            # Use calculation date for weather/solar data selection
            # But ALWAYS use current real time as "current_time" for charging window calculation
            calc_date = user_config.calculation_date or date.today()
            
            # CRITICAL: Normalize all datetimes to naive to avoid timezone comparison errors
            # Current time: ALWAYS use actual current time (when calculation is run)
            # This allows accurate charging window calculation regardless of selected date
            current_time = datetime.now().replace(microsecond=0)
            
            # Departure time - normalize to naive
            trip_departure = user_config.trip.departure_datetime
            if trip_departure:
                # Normalize to naive datetime (remove any timezone)
                trip_departure = normalize_datetime(trip_departure)
                
                # Safety check: if departure is in the past, warn or use current time + default
                if trip_departure <= current_time:
                    # Departure time is in the past, use default: 12 hours from now
                    trip_departure = current_time + timedelta(hours=12)
            else:
                # Default: 12 hours from current time
                trip_departure = current_time + timedelta(hours=12)
            
            battery_capacity_kwh = None
            battery_current_soc = 0.5
            battery_round_trip_eff = 0.90
            battery_max_dod = 0.90
            
            if user_config.battery_system:
                battery_capacity_kwh = user_config.battery_system.capacity_kwh
                battery_current_soc = user_config.battery_system.current_soc or 0.5
                battery_round_trip_eff = user_config.battery_system.round_trip_efficiency or 0.90
                battery_max_dod = user_config.battery_system.max_dod or 0.90
            
            # Calculate charging window
            charging_window_calc = ChargingWindowCalculator()
            charging_window = charging_window_calc.calculate_charging_window(
                current_time=current_time,
                departure_time=trip_departure,
                solar_data=solar_data,
                energy_needed_kwh=trip_energy_result.net_energy_kwh,
                battery_capacity_kwh=battery_capacity_kwh,
                battery_current_soc=battery_current_soc,
                battery_round_trip_eff=battery_round_trip_eff,
                battery_max_dod=battery_max_dod
            )
            
            # Step 7: Simulate energy balance (detailed hour-by-hour)
            charger_power = user_config.ev.charger_power_kw or 7.2
            
            simulator = EnergySimulator(
                battery_capacity_kwh=battery_capacity_kwh,
                battery_round_trip_eff=battery_round_trip_eff,
                battery_max_dod=battery_max_dod,
                battery_initial_soc=battery_current_soc,
                charger_power_kw=charger_power,
                charger_efficiency=0.93
            )
            
            trip_duration = duration_hours
            
            energy_balance = simulator.simulate(
                solar_data=solar_data,
                ev_energy_needed_kwh=trip_energy_result.net_energy_kwh,
                trip_departure_time=trip_departure,
                trip_duration_hours=trip_duration
            )
            
            # Step 8: Calculate daily solar statistics
            daily_stats = self.solar_calculator.calculate_daily_total(solar_data)
            
            # Step 9: Prepare results
            results = {
                'success': True,
                'trip_info': {
                    'distance_km': distance_km,
                    'duration_hours': duration_hours or (route_info.duration_hours if route_info else None),
                    'elevation_gain_m': elevation_gain,
                    'elevation_loss_m': elevation_loss
                },
                'energy_requirements': {
                    'net_energy_kwh': trip_energy_result.net_energy_kwh,
                    'total_energy_kwh': trip_energy_result.total_energy_kwh,
                    'base_energy_kwh': trip_energy_result.base_energy_kwh,
                    'speed_factor': trip_energy_result.speed_factor,
                    'terrain_factor': trip_energy_result.terrain_factor,
                    'temperature_factor': trip_energy_result.temperature_factor,
                    'regen_energy_kwh': trip_energy_result.regen_energy_kwh
                },
                'solar_generation': {
                    'total_energy_kwh': daily_stats['total_energy_kwh'],
                    'peak_power_kw': daily_stats['peak_power_kw'],
                    'average_power_kw': daily_stats['average_power_kw'],
                    'sunlight_hours': daily_stats['sunlight_hours'],
                    'peak_time': daily_stats['peak_time'].isoformat() if daily_stats['peak_time'] else None
                },
                'charging_window': {
                    'available_hours': charging_window.available_hours,
                    'solar_available_in_window_kwh': charging_window.solar_available_in_window,
                    'battery_energy_available_kwh': charging_window.battery_energy_available,
                    'grid_needed_kwh': charging_window.grid_needed,
                    'solar_sufficient': charging_window.solar_sufficient,
                    'total_energy_available_kwh': charging_window.total_energy_available,
                    'efficiency_breakdown': charging_window.efficiency_breakdown
                },
                'energy_balance': {
                    'total_solar_used_kwh': energy_balance.total_solar_used,
                    'total_battery_charged_kwh': energy_balance.total_battery_charged,
                    'total_battery_discharged_kwh': energy_balance.total_battery_discharged,
                    'total_grid_used_kwh': energy_balance.total_grid_used,
                    'total_ev_charged_kwh': energy_balance.total_ev_charged,
                    'solar_self_consumption': energy_balance.solar_self_consumption,
                    'trip_feasible': energy_balance.trip_feasible,
                    'feasibility_message': energy_balance.feasibility_message
                },
                'ev_specs': {
                    'model': user_config.ev.ev_model,
                    'battery_capacity_kwh': battery_capacity,
                    'efficiency_kwh_per_km': efficiency
                },
                'hourly_data': energy_balance.hourly_data.to_dict('records') if hasattr(energy_balance.hourly_data, 'to_dict') else None
            }
            
            return results
            
        except Exception as e:
            return {
                'success': False,
                'errors': [str(e)],
                'message': f'Error during calculation: {str(e)}'
            }


def main():
    """Example usage of the planner"""
    print("Solar EV Charging Planner - Example Usage")
    print("=" * 50)
    
    # Create example configuration
    from src.input.user_input import create_example_configuration
    
    user_config = create_example_configuration()
    
    # Initialize planner
    planner = SolarEVPlanner()
    
    # Plan trip
    print("\nPlanning trip...")
    results = planner.plan_trip(user_config)
    
    if results['success']:
        print("\n✓ Trip planning completed successfully!")
        print("\n" + "=" * 50)
        print("TRIP SUMMARY")
        print("=" * 50)
        print(f"Distance: {results['trip_info']['distance_km']:.2f} km")
        print(f"Energy Needed: {results['energy_requirements']['net_energy_kwh']:.2f} kWh")
        print(f"\nSolar Generation: {results['solar_generation']['total_energy_kwh']:.2f} kWh")
        print(f"Solar Used: {results['energy_balance']['total_solar_used_kwh']:.2f} kWh")
        print(f"Grid Used: {results['energy_balance']['total_grid_used_kwh']:.2f} kWh")
        print(f"\n{results['energy_balance']['feasibility_message']}")
        print(f"\nSolar Self-Consumption: {results['energy_balance']['solar_self_consumption']*100:.1f}%")
    else:
        print("\n✗ Error during planning:")
        for error in results.get('errors', []):
            print(f"  - {error}")


if __name__ == "__main__":
    main()

