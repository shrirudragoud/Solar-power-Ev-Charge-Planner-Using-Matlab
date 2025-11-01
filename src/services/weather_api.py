"""
Weather API Integration - Open-Meteo (free, no API key)
Alternative: Meteostat for historical data
"""

import requests
from typing import Optional, Dict, List
from datetime import date, datetime
import pandas as pd


class WeatherService:
    """Weather service using Open-Meteo API"""
    
    def __init__(self):
        self.base_url = "https://api.open-meteo.com/v1"
    
    def get_solar_data(self,
                      latitude: float,
                      longitude: float,
                      start_date: date,
                      end_date: Optional[date] = None,
                      timezone: str = "auto") -> pd.DataFrame:
        """
        Get solar irradiance data from Open-Meteo
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            start_date: Start date for data
            end_date: End date (if None, uses start_date)
            timezone: Timezone string (default: "auto")
            
        Returns:
            DataFrame with hourly solar data including:
            - time
            - global_horizontal_irradiance (W/m²) - calculated if not available
            - direct_normal_irradiance (W/m²)
            - diffuse_horizontal_irradiance (W/m²)
            - cloud_cover (%)
            - temperature_2m (°C)
        """
        if end_date is None:
            end_date = start_date
        
        # Determine which endpoint to use based on date
        from datetime import datetime, timedelta
        today = date.today()
        days_ahead = (start_date - today).days if start_date >= today else 0
        
        # Open-Meteo forecast provides ~7 days of data
        FORECAST_DAYS_LIMIT = 7
        
        # Decision logic:
        # - Past dates: Use archive endpoint
        # - Today to 7 days ahead: Use forecast endpoint
        # - Beyond 7 days: Use solar model (theoretical calculation based on location and date)
        use_archive = start_date < today
        
        if use_archive:
            # Historical data - use archive endpoint
            url = f"{self.base_url}/archive"
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "hourly": "cloud_cover,temperature_2m,shortwave_radiation",
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "timezone": timezone
            }
        elif days_ahead <= FORECAST_DAYS_LIMIT:
            # Today or near future (within 7 days) - use forecast endpoint
            # Forecast endpoint returns ~7 days of forecast data starting from now
            url = f"{self.base_url}/forecast"
            params = {
                "latitude": latitude,
                "longitude": longitude,
                "hourly": "cloud_cover,temperature_2m,shortwave_radiation",
                "timezone": timezone
                # Note: Forecast endpoint returns data starting from current time
                # We filter it to requested date range below
            }
        else:
            # Beyond forecast range (> 7 days in future)
            # Use theoretical solar model based on location, date, and seasonal averages
            # This is less accurate but provides reasonable estimates
            return self._generate_theoretical_solar_data(
                latitude, longitude, start_date, end_date, timezone
            )
        
        try:
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            data = response.json()
            
            hourly = data.get('hourly', {})
            if not hourly:
                raise ValueError("No hourly data in API response")
            
            # Create DataFrame with basic weather
            # Convert times and ensure they're naive (no timezone) to avoid comparison errors
            from src.utils.datetime_utils import normalize_datetime_series
            time_data = pd.to_datetime(hourly.get('time', []))
            # Use centralized normalization utility
            time_data = normalize_datetime_series(time_data)
            
            df = pd.DataFrame({
                'time': time_data,
                'cloud_cover': hourly.get('cloud_cover', []),
                'temperature': hourly.get('temperature_2m', []),
                'shortwave_radiation': hourly.get('shortwave_radiation', [])  # W/m² (similar to GHI)
            })
            
            # CRITICAL: Filter data to requested date range
            # Convert time column to date for filtering
            df['date'] = pd.to_datetime(df['time']).dt.date
            
            # Filter to requested date range
            mask = (df['date'] >= start_date) & (df['date'] <= end_date)
            df_filtered = df[mask].copy()
            
            # Check if we have data for requested date(s)
            if len(df_filtered) == 0:
                # No data for requested date - might be beyond forecast range
                if days_ahead > FORECAST_DAYS_LIMIT:
                    # Fall back to theoretical model
                    return self._generate_theoretical_solar_data(
                        latitude, longitude, start_date, end_date, timezone
                    )
                else:
                    raise ValueError(
                        f"No weather data available for date {start_date}. "
                        f"Forecast data may not cover this date."
                    )
            
            # Drop the temporary date column
            df = df_filtered.drop('date', axis=1)
            
            # Reset index
            df = df.reset_index(drop=True)
            
            # Use shortwave_radiation as GHI (they're similar)
            if 'shortwave_radiation' in df.columns and df['shortwave_radiation'].notna().any():
                df['ghi'] = df['shortwave_radiation'].fillna(0)
            else:
                # Estimate GHI from cloud cover (rough approximation)
                df['ghi'] = self._estimate_ghi_from_cloud_cover(
                    df['cloud_cover'], latitude, df['time']
                )
            
            df['dni'] = df['ghi'] * 0.7  # Rough estimate
            df['dhi'] = df['ghi'] * 0.3  # Rough estimate
            df['cloud_cover'] = df['cloud_cover'].fillna(0)
            df['temperature'] = df['temperature'].fillna(20)  # Default temperature
            
            return df
            
        except requests.RequestException as e:
            raise ConnectionError(f"Failed to fetch weather data: {str(e)}")
        except (KeyError, ValueError) as e:
            raise ValueError(f"Error processing weather data: {str(e)}")
    
    def _generate_theoretical_solar_data(self,
                                         latitude: float,
                                         longitude: float,
                                         start_date: date,
                                         end_date: date,
                                         timezone: str = "auto") -> pd.DataFrame:
        """
        Generate theoretical solar data for dates beyond forecast range (>7 days).
        Uses solar models based on location, date, and typical seasonal patterns.
        
        This provides reasonable estimates but is less accurate than actual forecast data.
        """
        import numpy as np
        from datetime import datetime, timedelta
        
        # Generate hourly timestamps for the date range
        # For single date: generate 24 hours (00:00 to 23:00)
        start_datetime = datetime.combine(start_date, datetime.min.time())
        end_datetime = datetime.combine(end_date, datetime.max.time()) + timedelta(hours=23)
        
        # Create hourly time series (24 hours per day)
        time_series = pd.date_range(start=start_datetime, end=end_datetime, freq='h', inclusive='left')  # 'h' for hourly
        
        # Normalize to naive
        from src.utils.datetime_utils import normalize_datetime_series
        time_series = normalize_datetime_series(time_series)
        
        # Calculate day of year for seasonal variations
        day_of_year = pd.Series([d.timetuple().tm_yday for d in time_series])
        
        # Solar declination (varies with day of year)
        n = day_of_year
        declination = 23.45 * np.sin(np.radians(360 * (284 + n) / 365))
        
        # Hour angle (solar time)
        hour = pd.Series([d.hour for d in time_series])
        hour_angle = (hour - 12) * 15  # Degrees
        
        # Solar elevation angle
        lat_rad = np.radians(latitude)
        dec_rad = np.radians(declination)
        ha_rad = np.radians(hour_angle)
        
        sin_elevation = (
            np.sin(lat_rad) * np.sin(dec_rad) +
            np.cos(lat_rad) * np.cos(dec_rad) * np.cos(ha_rad)
        )
        elevation = np.arcsin(np.clip(sin_elevation, -1, 1))
        elevation_deg = np.degrees(elevation)
        
        # Theoretical clear-sky GHI (W/m²)
        # Maximum at solar noon, reduces with elevation angle
        max_ghi = 1000  # W/m² (clear sky maximum)
        elevation_factor = np.maximum(0, np.sin(elevation))
        
        # Clear-sky GHI calculation
        clear_sky_ghi = max_ghi * elevation_factor
        
        # Add some realistic variation (slight cloud cover estimate based on season)
        # Use typical seasonal patterns (less variation in winter, more in monsoon)
        seasonal_factor = 0.85 + 0.15 * np.sin(2 * np.pi * (n - 80) / 365)  # Rough seasonal pattern
        cloud_factor = seasonal_factor  # Simplified: lower in winter/high monsoon
        
        # Estimated actual GHI (accounting for typical cloud cover)
        estimated_ghi = clear_sky_ghi * cloud_factor
        
        # Create DataFrame similar to actual API response format
        df = pd.DataFrame({
            'time': time_series,
            'cloud_cover': (1 - cloud_factor) * 100,  # Estimate cloud cover
            'temperature': 20 + 10 * np.sin(2 * np.pi * (n - 80) / 365),  # Seasonal temp estimate
            'shortwave_radiation': estimated_ghi,
            'ghi': estimated_ghi,
            'dni': estimated_ghi * 0.7,
            'dhi': estimated_ghi * 0.3
        })
        
        return df
    
    def _estimate_ghi_from_cloud_cover(self, cloud_cover: pd.Series, 
                                       latitude: float, 
                                       time_series: pd.Series) -> pd.Series:
        """
        Estimate GHI from cloud cover (simplified model)
        
        Args:
            cloud_cover: Cloud cover percentage (0-100)
            latitude: Location latitude
            time_series: Series of datetime values
            
        Returns:
            Estimated GHI in W/m²
        """
        import numpy as np
        
        # Rough maximum clear-sky GHI at noon (varies by latitude and season)
        # This is a simplified model - in production, use proper solar models
        day_of_year = time_series.dt.dayofyear
        n = day_of_year
        
        # Solar declination
        declination = 23.45 * np.sin(np.radians(360 * (284 + n) / 365))
        
        # Approximate maximum clear-sky irradiance (W/m²)
        max_irradiance = 1000 * (1 - 0.5 * abs(np.sin(np.radians(latitude - declination))))
        
        # Reduce based on cloud cover
        # Clear sky: 100%, Heavy clouds: ~10-20%
        cloud_factor = 1 - (cloud_cover / 100) * 0.8
        
        # Account for time of day (simple approximation)
        hour = time_series.dt.hour
        # Assume sun is up roughly 6 AM to 6 PM, peak at noon
        hour_factor = np.where(
            (hour >= 6) & (hour <= 18),
            np.maximum(0.3, 1 - abs(hour - 12) / 6),  # Peak at noon
            0
        )
        
        estimated_ghi = max_irradiance * cloud_factor * hour_factor
        
        return pd.Series(estimated_ghi, index=cloud_cover.index)
    
    def get_historical_solar_data(self,
                                 latitude: float,
                                 longitude: float,
                                 start_date: date,
                                 end_date: date,
                                 timezone: str = "auto") -> pd.DataFrame:
        """
        Get historical solar data (if available)
        Note: Open-Meteo may have limited historical data
        """
        url = f"{self.base_url}/forecast"
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": "global_horizontal_irradiance,cloud_cover,temperature_2m",
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "timezone": timezone
        }
        
        # Same implementation as get_solar_data
        return self.get_solar_data(latitude, longitude, start_date, end_date, timezone)


# Convenience function
def get_weather_data(latitude: float,
                    longitude: float,
                    date: date,
                    timezone: str = "auto") -> pd.DataFrame:
    """
    Convenience function to get weather data
    
    Args:
        latitude: Location latitude
        longitude: Location longitude
        date: Date for data
        timezone: Timezone string
        
    Returns:
        DataFrame with hourly weather data
    """
    service = WeatherService()
    return service.get_solar_data(latitude, longitude, date, timezone=timezone)

