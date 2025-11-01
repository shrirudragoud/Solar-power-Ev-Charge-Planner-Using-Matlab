"""
Solar Power Generation Calculator
Based on mathematical models from Solar_EV_Charging_Math_and_Technical_Analysis.md
"""

import pandas as pd
import numpy as np
from typing import Optional
from datetime import date
from math import cos, radians, degrees, asin
import configparser
import os


class SolarCalculator:
    """Calculate solar power generation based on weather data and system configuration"""
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize solar calculator
        
        Args:
            config_path: Path to config file with default values
        """
        # Default values (can be overridden from config)
        self.default_panel_efficiency = 0.18  # 18%
        self.default_inverter_efficiency = 0.96  # 96%
        self.stc_irradiance = 1000.0  # W/m² (Standard Test Conditions)
        
        # Temperature coefficient (typically -0.3% to -0.5% per °C)
        self.temp_coefficient = -0.004  # -0.4% per °C
        
        # Load config if available
        if config_path and os.path.exists(config_path):
            self._load_config(config_path)
    
    def _load_config(self, config_path: str):
        """Load default values from config file"""
        config = configparser.ConfigParser()
        config.read(config_path)
        if 'DEFAULTS' in config:
            defaults = config['DEFAULTS']
            self.default_panel_efficiency = float(defaults.get('DEFAULT_PANEL_EFFICIENCY', 0.18))
            self.default_inverter_efficiency = float(defaults.get('DEFAULT_INVERTER_EFFICIENCY', 0.96))
    
    def calculate_solar_generation(self,
                                  weather_data: pd.DataFrame,
                                  num_panels: int,
                                  panel_wattage: float,
                                  panel_efficiency: Optional[float] = None,
                                  inverter_efficiency: Optional[float] = None,
                                  tilt_angle: Optional[float] = None,
                                  azimuth: Optional[float] = None,
                                  latitude: Optional[float] = None) -> pd.DataFrame:
        """
        Calculate hourly solar power generation
        
        Args:
            weather_data: DataFrame with columns: time, ghi, cloud_cover, temperature
            num_panels: Number of solar panels
            panel_wattage: Wattage per panel (W)
            panel_efficiency: Panel efficiency (0-1), uses default if None
            inverter_efficiency: Inverter efficiency (0-1), uses default if None
            tilt_angle: Panel tilt angle in degrees (optional)
            azimuth: Panel azimuth in degrees (180 = South in Northern Hemisphere, optional)
            latitude: Location latitude for tilt optimization (optional)
            
        Returns:
            DataFrame with hourly solar generation data
        """
        # Use defaults if not provided
        eta_panel = panel_efficiency if panel_efficiency is not None else self.default_panel_efficiency
        eta_inverter = inverter_efficiency if inverter_efficiency is not None else self.default_inverter_efficiency
        
        # Total rated capacity
        p_rated = num_panels * panel_wattage  # Watts
        
        # Initialize result dataframe
        result = weather_data.copy()
        
        # Calculate weather correction factor
        # F_weather = 1 - (cloud_cover / 100) * alpha_cloud
        alpha_cloud = self._get_cloud_attenuation_factor(result['cloud_cover'])
        result['weather_factor'] = 1 - (result['cloud_cover'] / 100.0) * alpha_cloud
        
        # Calculate tilt/orientation factor
        if tilt_angle is not None and latitude is not None:
            result['tilt_factor'] = self._calculate_tilt_factor(
                result['time'], latitude, tilt_angle, azimuth
            )
        else:
            # Assume optimal tilt if not specified
            if latitude is not None:
                optimal_tilt = abs(latitude)
                result['tilt_factor'] = self._calculate_tilt_factor(
                    result['time'], latitude, optimal_tilt, 180  # South-facing
                )
            else:
                result['tilt_factor'] = 1.0  # Default to 100% if no location info
        
        # Calculate temperature correction
        result['temp_factor'] = self._calculate_temperature_factor(result['temperature'])
        
        # Calculate solar power generation
        # P_solar = P_rated × (G_actual / G_STC) × F_weather × F_tilt × F_temp × η_inverter
        result['power_watts'] = (
            p_rated *
            (result['ghi'] / self.stc_irradiance) *
            result['weather_factor'] *
            result['tilt_factor'] *
            result['temp_factor'] *
            eta_inverter
        )
        
        # Ensure no negative values
        result['power_watts'] = result['power_watts'].clip(lower=0)
        
        # Calculate energy per hour (kWh)
        # E = P × Δt / 1,000,000 (P in W, Δt = 3600s, convert to kWh)
        result['energy_kwh'] = result['power_watts'] * 3600 / 1_000_000
        
        # Calculate cumulative energy
        result['cumulative_energy_kwh'] = result['energy_kwh'].cumsum()
        
        return result
    
    def _get_cloud_attenuation_factor(self, cloud_cover: pd.Series) -> pd.Series:
        """
        Get cloud attenuation factor based on cloud cover percentage
        
        Args:
            cloud_cover: Series of cloud cover percentages (0-100)
            
        Returns:
            Series of attenuation factors
        """
        # Light clouds (0-30%): alpha ≈ 0.2
        # Moderate clouds (30-70%): alpha ≈ 0.5
        # Heavy clouds (70-100%): alpha ≈ 0.7-0.9
        
        alpha = pd.Series(index=cloud_cover.index, dtype=float)
        
        light = cloud_cover <= 30
        moderate = (cloud_cover > 30) & (cloud_cover <= 70)
        heavy = cloud_cover > 70
        
        alpha[light] = 0.2
        alpha[moderate] = 0.5
        alpha[heavy] = 0.75
        
        return alpha
    
    def _calculate_tilt_factor(self,
                              time_series: pd.Series,
                              latitude: float,
                              tilt_angle: float,
                              azimuth: Optional[float] = None) -> pd.Series:
        """
        Calculate tilt and orientation correction factor
        
        Args:
            time_series: Series of datetime values
            latitude: Location latitude
            tilt_angle: Panel tilt angle in degrees
            azimuth: Panel azimuth in degrees (180 = South in NH)
            
        Returns:
            Series of correction factors (0-1)
        """
        # Simplified tilt factor calculation
        # For more accurate calculation, would need solar position (altitude, azimuth)
        
        # For now, use a simplified model based on sun elevation
        # Optimal would be cos(incident_angle) / cos(zenith_angle)
        
        if azimuth is None:
            azimuth = 180  # Default to South-facing
        
        # Calculate day of year for each timestamp
        day_of_year = time_series.dt.dayofyear
        n = day_of_year
        
        # Solar declination (in degrees)
        declination = 23.45 * np.sin(np.radians(360 * (284 + n) / 365))
        
        # Hour angle (approximate, assuming noon is at 12:00)
        hours_from_noon = (time_series.dt.hour + time_series.dt.minute / 60.0) - 12.0
        
        # Simplified solar elevation angle
        # Elevation = arcsin(sin(lat) * sin(dec) + cos(lat) * cos(dec) * cos(hour_angle))
        lat_rad = np.radians(latitude)  # Use numpy version for scalar
        dec_rad = np.radians(declination)  # Use numpy version for Series
        hour_angle_rad = np.radians(hours_from_noon * 15)  # 15 degrees per hour
        
        sin_elevation = (
            np.sin(lat_rad) * np.sin(dec_rad) +
            np.cos(lat_rad) * np.cos(dec_rad) * np.cos(hour_angle_rad)
        )
        elevation_rad = np.arcsin(np.clip(sin_elevation, -1, 1))
        
        # Tilt factor approximation
        # Optimal when panel normal aligns with sun direction
        # Simplified: factor reduces as sun elevation decreases
        # For panels tilted at optimal angle (latitude), factor is near 1.0 at noon
        
        # Zenith angle
        zenith_rad = np.pi / 2 - elevation_rad
        
        # Incident angle calculation (simplified)
        # For south-facing panels in northern hemisphere:
        panel_tilt_rad = np.radians(tilt_angle)  # Use numpy version
        panel_azimuth_rad = np.radians(azimuth)  # Use numpy version
        
        # Simplified incident angle
        # More accurate calculation would need proper solar azimuth
        incident_angle_rad = np.abs(zenith_rad - panel_tilt_rad)
        
        # Tilt factor: cos(incident) / cos(zenith) when sun is up, else 0
        factor = pd.Series(index=time_series.index, dtype=float)
        
        sun_up = elevation_rad > 0
        factor[sun_up] = np.cos(incident_angle_rad[sun_up]) / np.maximum(np.cos(zenith_rad[sun_up]), 0.1)
        factor[~sun_up] = 0.0
        
        # Clip to reasonable range
        factor = factor.clip(0.0, 1.0)
        
        return factor
    
    def _calculate_temperature_factor(self, temperature: pd.Series) -> pd.Series:
        """
        Calculate temperature correction factor
        
        Args:
            temperature: Series of ambient temperatures (°C)
            
        Returns:
            Series of temperature correction factors
        """
        # P_corrected = P_STC × [1 + γ × (T_cell - T_STC)]
        # where T_STC = 25°C, γ = -0.004 per °C
        
        t_stc = 25.0  # Standard Test Conditions temperature
        t_cell = temperature + 20  # Rough approximation: cell temp ≈ ambient + 20°C
        
        factor = 1 + self.temp_coefficient * (t_cell - t_stc)
        
        # Don't let factor go negative or too high
        factor = factor.clip(0.7, 1.1)
        
        return factor
    
    def calculate_daily_total(self, solar_data: pd.DataFrame) -> dict:
        """
        Calculate daily totals and statistics
        
        Args:
            solar_data: DataFrame from calculate_solar_generation
            
        Returns:
            Dictionary with daily statistics
        """
        return {
            'total_energy_kwh': solar_data['energy_kwh'].sum(),
            'peak_power_kw': solar_data['power_watts'].max() / 1000.0,
            'average_power_kw': solar_data['power_watts'].mean() / 1000.0,
            'sunlight_hours': len(solar_data[solar_data['power_watts'] > 0]),
            'peak_time': solar_data.loc[solar_data['power_watts'].idxmax(), 'time'] if len(solar_data) > 0 else None
        }


# Convenience function
def calculate_solar_generation(weather_data: pd.DataFrame,
                              num_panels: int,
                              panel_wattage: float,
                              **kwargs) -> pd.DataFrame:
    """
    Convenience function to calculate solar generation
    
    Args:
        weather_data: Weather DataFrame with time, ghi, cloud_cover, temperature
        num_panels: Number of solar panels
        panel_wattage: Wattage per panel (W)
        **kwargs: Additional arguments for SolarCalculator.calculate_solar_generation
        
    Returns:
        DataFrame with solar generation data
    """
    calculator = SolarCalculator()
    return calculator.calculate_solar_generation(weather_data, num_panels, panel_wattage, **kwargs)

