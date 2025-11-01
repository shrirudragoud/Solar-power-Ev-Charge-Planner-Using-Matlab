"""
Geocoding API - Convert city names to coordinates
Uses Nominatim (OpenStreetMap) - free, no API key required
"""

import requests
from typing import Optional, Tuple
import time


class GeocodingService:
    """Geocoding service using Nominatim API"""
    
    def __init__(self):
        self.base_url = "https://nominatim.openstreetmap.org/search"
        self.headers = {
            'User-Agent': 'Solar-EV-Planner/1.0'  # Required by Nominatim
        }
        self.last_request_time = 0
        self.min_delay = 1.0  # Rate limit: 1 request per second
    
    def _rate_limit(self):
        """Respect rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_delay:
            time.sleep(self.min_delay - time_since_last)
        self.last_request_time = time.time()
    
    def geocode(self, query: str, limit: int = 1) -> Optional[Tuple[float, float, str]]:
        """
        Convert city/address name to coordinates
        
        Args:
            query: City name or address (e.g., "Mumbai, India")
            limit: Maximum number of results to return
            
        Returns:
            Tuple of (latitude, longitude, display_name) or None if not found
        """
        if not query or not query.strip():
            return None
        
        self._rate_limit()
        
        params = {
            'q': query,
            'format': 'json',
            'limit': limit,
            'addressdetails': 1
        }
        
        try:
            response = requests.get(self.base_url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data and len(data) > 0:
                result = data[0]
                lat = float(result['lat'])
                lon = float(result['lon'])
                display_name = result.get('display_name', query)
                return (lat, lon, display_name)
            
            return None
            
        except requests.RequestException as e:
            print(f"Geocoding error: {e}")
            return None
        except (KeyError, ValueError) as e:
            print(f"Error parsing geocoding response: {e}")
            return None
    
    def reverse_geocode(self, latitude: float, longitude: float) -> Optional[str]:
        """
        Convert coordinates to address name
        
        Args:
            latitude: Latitude
            longitude: Longitude
            
        Returns:
            Address string or None
        """
        self._rate_limit()
        
        url = "https://nominatim.openstreetmap.org/reverse"
        params = {
            'lat': latitude,
            'lon': longitude,
            'format': 'json'
        }
        
        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            return data.get('display_name', None)
            
        except requests.RequestException:
            return None


# Convenience function
def get_coordinates(city_name: str) -> Optional[Tuple[float, float, str]]:
    """
    Get coordinates for a city name
    
    Args:
        city_name: Name of the city (e.g., "Mumbai, India")
        
    Returns:
        Tuple of (latitude, longitude, display_name) or None
    """
    service = GeocodingService()
    return service.geocode(city_name)

