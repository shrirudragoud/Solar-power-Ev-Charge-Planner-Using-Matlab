"""
User Input Handler - Collects and validates user inputs
"""

from dataclasses import dataclass
from typing import Optional
from datetime import datetime, date
import pytz


@dataclass
class SolarSystemInput:
    """Solar panel system configuration"""
    num_panels: int
    panel_wattage: float  # Watts per panel
    panel_efficiency: Optional[float] = None  # If None, will use default
    inverter_efficiency: Optional[float] = None
    tilt_angle: Optional[float] = None  # Degrees from horizontal
    azimuth: Optional[float] = None  # Degrees (0=North, 180=South in NH)
    
    def get_total_capacity(self) -> float:
        """Get total solar capacity in kW"""
        return (self.num_panels * self.panel_wattage) / 1000.0


@dataclass
class BatterySystemInput:
    """Battery storage system configuration"""
    capacity_kwh: float
    round_trip_efficiency: Optional[float] = None
    max_dod: Optional[float] = None  # Maximum depth of discharge (0.8 = 80%)
    current_soc: Optional[float] = None  # Current state of charge (0.0 to 1.0)
    
    def get_usable_capacity(self) -> float:
        """Get usable battery capacity considering DOD"""
        dod = self.max_dod if self.max_dod else 0.90
        return self.capacity_kwh * dod


@dataclass
class EVInput:
    """Electric vehicle configuration"""
    ev_model: str
    battery_capacity_kwh: Optional[float] = None  # Override if custom
    efficiency_kwh_per_km: Optional[float] = None  # Override if custom
    current_soc: Optional[float] = None  # Current state of charge (0.0 to 1.0)
    charger_power_kw: Optional[float] = None  # Charger power rating (default: 7.2)


@dataclass
class LocationInput:
    """Location information"""
    latitude: float
    longitude: float
    address: Optional[str] = None  # Human-readable address
    timezone: Optional[str] = None  # e.g., 'America/New_York'
    
    def __post_init__(self):
        """Set default timezone based on coordinates if not provided"""
        if self.timezone is None:
            # Simple approximation - in production, use timezonefinder library
            self.timezone = 'UTC'  # Default, should be improved


@dataclass
class TripInput:
    """Trip planning information"""
    origin_latitude: float
    origin_longitude: float
    destination_latitude: float
    destination_longitude: float
    origin_address: Optional[str] = None
    destination_address: Optional[str] = None
    departure_datetime: Optional[datetime] = None
    arrival_datetime: Optional[datetime] = None
    estimated_distance_km: Optional[float] = None  # If provided, skips API call
    estimated_duration_hours: Optional[float] = None
    average_speed_kmh: Optional[float] = None  # Optional, for consumption calc


@dataclass
class UserConfiguration:
    """Complete user configuration"""
    solar_system: SolarSystemInput
    ev: EVInput
    home_location: LocationInput
    trip: TripInput
    battery_system: Optional[BatterySystemInput] = None
    calculation_date: Optional[date] = None  # Date for solar calculation
    
    def validate(self) -> list:
        """
        Validate user inputs
        
        Returns:
            List of error messages (empty if valid)
        """
        errors = []
        
        # Solar system validation
        if self.solar_system.num_panels <= 0:
            errors.append("Number of solar panels must be positive")
        if self.solar_system.panel_wattage <= 0:
            errors.append("Solar panel wattage must be positive")
        
        # Battery validation
        if self.battery_system:
            if self.battery_system.capacity_kwh <= 0:
                errors.append("Battery capacity must be positive")
            if self.battery_system.current_soc:
                if not 0 <= self.battery_system.current_soc <= 1:
                    errors.append("Battery SOC must be between 0 and 1")
        
        # EV validation
        if not self.ev.ev_model:
            errors.append("EV model must be specified")
        if self.ev.current_soc is not None:
            if not 0 <= self.ev.current_soc <= 1:
                errors.append("EV SOC must be between 0 and 1")
        
        # Location validation
        if not -90 <= self.home_location.latitude <= 90:
            errors.append("Latitude must be between -90 and 90")
        if not -180 <= self.home_location.longitude <= 180:
            errors.append("Longitude must be between -180 and 180")
        
        # Trip validation
        if not -90 <= self.trip.origin_latitude <= 90:
            errors.append("Origin latitude must be between -90 and 90")
        if not -180 <= self.trip.origin_longitude <= 180:
            errors.append("Origin longitude must be between -180 and 180")
        if not -90 <= self.trip.destination_latitude <= 90:
            errors.append("Destination latitude must be between -90 and 90")
        if not -180 <= self.trip.destination_longitude <= 180:
            errors.append("Destination longitude must be between -180 and 180")
        
        return errors


def create_example_configuration() -> UserConfiguration:
    """Create an example configuration for testing"""
    solar = SolarSystemInput(
        num_panels=10,
        panel_wattage=400,
        panel_efficiency=0.18,
        tilt_angle=30,
        azimuth=180  # South-facing
    )
    
    battery = BatterySystemInput(
        capacity_kwh=13.5,
        round_trip_efficiency=0.90,
        max_dod=0.90,
        current_soc=0.50
    )
    
    ev = EVInput(
        ev_model="Tesla Model 3 Standard",
        current_soc=0.80,
        charger_power_kw=7.2
    )
    
    home = LocationInput(
        latitude=40.7128,  # New York City
        longitude=-74.0060,
        address="New York, NY, USA",
        timezone="America/New_York"
    )
    
    trip = TripInput(
        origin_latitude=40.7128,
        origin_longitude=-74.0060,
        origin_address="New York, NY",
        destination_latitude=40.7580,
        destination_longitude=-73.9855,
        destination_address="Central Park, NY",
        departure_datetime=datetime(2024, 6, 15, 10, 0),
        average_speed_kmh=60
    )
    
    return UserConfiguration(
        solar_system=solar,
        battery_system=battery,
        ev=ev,
        home_location=home,
        trip=trip,
        calculation_date=date(2024, 6, 15)
    )

