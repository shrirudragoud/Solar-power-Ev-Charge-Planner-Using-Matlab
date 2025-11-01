"""
Example usage script for Solar EV Charging Planner
Run this from the project root directory
"""

import sys
from datetime import date, datetime

# Add src to path for imports
sys.path.insert(0, '.')

from src.main import SolarEVPlanner
from src.input.user_input import (
    UserConfiguration, SolarSystemInput, BatterySystemInput,
    EVInput, LocationInput, TripInput
)
from datetime import timedelta


def main():
    """Example trip planning"""
    print("=" * 60)
    print("Solar EV Charging Planner - Example Usage")
    print("=" * 60)
    
    # Example 1: NYC to Central Park
    print("\nExample: Trip from NYC to Central Park")
    print("-" * 60)
    
    # Solar System: 10 panels, 400W each
    solar = SolarSystemInput(
        num_panels=10,
        panel_wattage=400,  # 400W per panel = 4 kW total
        panel_efficiency=0.18,  # 18% efficiency
        inverter_efficiency=0.96,  # 96% inverter efficiency
        tilt_angle=30,  # 30-degree tilt
        azimuth=180  # South-facing (180°)
    )
    
    # Battery: 13.5 kWh Tesla Powerwall-style
    battery = BatterySystemInput(
        capacity_kwh=13.5,
        round_trip_efficiency=0.90,  # 90% round-trip efficiency
        max_dod=0.90,  # Use 90% of capacity
        current_soc=0.50  # Currently at 50% charge
    )
    
    # EV: Tesla Model 3
    ev = EVInput(
        ev_model="Tesla Model 3 Standard",
        current_soc=0.80,  # EV at 80% charge
        charger_power_kw=7.2  # Level 2 charger, 7.2 kW
    )
    
    # Location: New York City
    home = LocationInput(
        latitude=40.7128,
        longitude=-74.0060,
        address="New York, NY",
        timezone="America/New_York"
    )
    
    # Trip: NYC to Central Park (short trip for demo)
    # Use today's date for calculation (weather API works best with current dates)
    today = date.today()
    
    trip = TripInput(
        origin_latitude=40.7128,
        origin_longitude=-74.0060,
        origin_address="New York, NY",
        destination_latitude=40.7829,  # Central Park area
        destination_longitude=-73.9654,
        destination_address="Central Park, NY",
        departure_datetime=datetime.combine(today, datetime.min.time().replace(hour=10)),  # Today at 10 AM
        average_speed_kmh=50  # Average speed 50 km/h
    )
    
    # Create configuration
    config = UserConfiguration(
        solar_system=solar,
        battery_system=battery,
        ev=ev,
        home_location=home,
        trip=trip,
        calculation_date=today  # Use today's date for weather data
    )
    
    # Initialize planner
    print("\nInitializing planner...")
    planner = SolarEVPlanner()
    
    # Plan trip
    print("Calculating route and energy requirements...")
    print("Fetching weather data...")
    print("Calculating solar generation...")
    print("Simulating energy balance...")
    
    results = planner.plan_trip(config)
    
    if results['success']:
        print("\n" + "=" * 60)
        print("TRIP PLANNING RESULTS")
        print("=" * 60)
        
        # Trip Information
        trip_info = results['trip_info']
        print(f"\n📍 TRIP INFORMATION")
        print(f"   Distance: {trip_info['distance_km']:.2f} km")
        if trip_info['duration_hours']:
            print(f"   Duration: {trip_info['duration_hours']:.2f} hours")
        if trip_info.get('elevation_gain_m'):
            print(f"   Elevation Gain: {trip_info['elevation_gain_m']:.1f} m")
        
        # Energy Requirements
        energy_req = results['energy_requirements']
        print(f"\n🔋 ENERGY REQUIREMENTS")
        print(f"   Net Energy Needed: {energy_req['net_energy_kwh']:.2f} kWh")
        print(f"   Base Energy: {energy_req['base_energy_kwh']:.2f} kWh")
        print(f"   Speed Factor: {energy_req['speed_factor']:.2f}x")
        print(f"   Terrain Factor: {energy_req['terrain_factor']:.2f}x")
        print(f"   Temperature Factor: {energy_req['temperature_factor']:.2f}x")
        print(f"   Regen Recovery: {energy_req['regen_energy_kwh']:.2f} kWh")
        
        # Solar Generation
        solar_gen = results['solar_generation']
        print(f"\n☀️ SOLAR GENERATION")
        print(f"   Total Daily Generation: {solar_gen['total_energy_kwh']:.2f} kWh")
        print(f"   Peak Power: {solar_gen['peak_power_kw']:.2f} kW")
        print(f"   Average Power: {solar_gen['average_power_kw']:.2f} kW")
        print(f"   Sunlight Hours: {solar_gen['sunlight_hours']}")
        if solar_gen['peak_time']:
            print(f"   Peak Time: {solar_gen['peak_time']}")
        
        # Energy Balance
        energy_bal = results['energy_balance']
        print(f"\n⚡ ENERGY BALANCE")
        print(f"   Solar Used: {energy_bal['total_solar_used_kwh']:.2f} kWh")
        print(f"   Battery Charged: {energy_bal['total_battery_charged_kwh']:.2f} kWh")
        print(f"   Battery Discharged: {energy_bal['total_battery_discharged_kwh']:.2f} kWh")
        print(f"   Grid Used: {energy_bal['total_grid_used_kwh']:.2f} kWh")
        print(f"   EV Charged: {energy_bal['total_ev_charged_kwh']:.2f} kWh")
        print(f"   Solar Self-Consumption: {energy_bal['solar_self_consumption']*100:.1f}%")
        
        # Feasibility
        print(f"\n✅ FEASIBILITY")
        print(f"   {energy_bal['feasibility_message']}")
        if energy_bal['trip_feasible']:
            print(f"   ✓ Trip is feasible!")
        else:
            print(f"   ⚠ Trip may need more energy from grid")
        
        # EV Specs
        ev_specs = results['ev_specs']
        print(f"\n🚗 EV SPECIFICATIONS")
        print(f"   Model: {ev_specs['model']}")
        print(f"   Battery Capacity: {ev_specs['battery_capacity_kwh']:.1f} kWh")
        print(f"   Efficiency: {ev_specs['efficiency_kwh_per_km']:.3f} kWh/km")
        
        print("\n" + "=" * 60)
        print("Analysis complete!")
        print("=" * 60)
        
    else:
        print("\n❌ ERROR")
        print("=" * 60)
        print(f"Message: {results.get('message', 'Unknown error')}")
        print("\nErrors:")
        for error in results.get('errors', []):
            print(f"  - {error}")


if __name__ == "__main__":
    main()

