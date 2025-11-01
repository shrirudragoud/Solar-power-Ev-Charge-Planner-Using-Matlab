"""
Distance and Route Calculation using OpenRouteService API
Alternative: OSRM (free, no API key)
"""

import requests
from typing import Optional, Tuple, Dict
from dataclasses import dataclass
import configparser
import os


@dataclass
class RouteInfo:
    """Route information result"""
    distance_km: float
    duration_seconds: float
    duration_hours: float
    geometry: Optional[list] = None  # Route coordinates
    elevation_gain: Optional[float] = None  # meters
    elevation_loss: Optional[float] = None  # meters


class DistanceCalculator:
    """Calculate distance and route using OpenRouteService or OSRM"""
    
    def __init__(self, api_key: Optional[str] = None, use_osrm: bool = True):
        """
        Initialize distance calculator
        
        Args:
            api_key: OpenRouteService API key (optional if using OSRM)
            use_osrm: If True, use free OSRM service (no API key needed)
        """
        self.api_key = api_key
        self.use_osrm = use_osrm
        
        # OSRM public instance (no API key needed)
        self.osrm_base_url = "https://router.project-osrm.org"
        
        # OpenRouteService (requires API key for higher limits)
        self.ors_base_url = "https://api.openrouteservice.org/v2"
        
    def _load_config(self) -> Optional[str]:
        """Load API key from config file"""
        config_paths = ['config.ini', 'config.example.ini']
        for config_path in config_paths:
            if os.path.exists(config_path):
                config = configparser.ConfigParser()
                config.read(config_path)
                if 'APIS' in config and 'OPENROUTESERVICE_API_KEY' in config['APIS']:
                    key = config['APIS']['OPENROUTESERVICE_API_KEY']
                    if key:
                        return key
        return None
    
    def calculate_distance_osrm(self, 
                                origin_lat: float, 
                                origin_lon: float,
                                dest_lat: float, 
                                dest_lon: float) -> RouteInfo:
        """
        Calculate route using OSRM (free, no API key)
        
        Args:
            origin_lat: Origin latitude
            origin_lon: Origin longitude
            dest_lat: Destination latitude
            dest_lon: Destination longitude
            
        Returns:
            RouteInfo object with distance and duration
        """
        url = f"{self.osrm_base_url}/route/v1/driving/{origin_lon},{origin_lat};{dest_lon},{dest_lat}"
        params = {
            "overview": "full",
            "geometries": "geojson",
            "steps": "false"
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data['code'] != 'Ok':
                raise ValueError(f"OSRM API error: {data.get('message', 'Unknown error')}")
            
            route = data['routes'][0]
            distance_m = route['distance']  # meters
            duration_s = route['duration']  # seconds
            
            geometry = route['geometry']['coordinates'] if 'geometry' in route else None
            
            return RouteInfo(
                distance_km=distance_m / 1000.0,
                duration_seconds=duration_s,
                duration_hours=duration_s / 3600.0,
                geometry=geometry
            )
            
        except requests.RequestException as e:
            raise ConnectionError(f"Failed to connect to OSRM API: {str(e)}")
        except (KeyError, IndexError) as e:
            raise ValueError(f"Unexpected API response format: {str(e)}")
    
    def calculate_distance_ors(self,
                               origin_lat: float,
                               origin_lon: float,
                               dest_lat: float,
                               dest_lon: float) -> RouteInfo:
        """
        Calculate route using OpenRouteService (requires API key)
        
        Args:
            origin_lat: Origin latitude
            origin_lon: Origin longitude
            dest_lat: Destination latitude
            dest_lon: Destination longitude
            
        Returns:
            RouteInfo object with distance and duration
        """
        if not self.api_key:
            # Try to load from config
            self.api_key = self._load_config()
            if not self.api_key:
                raise ValueError("OpenRouteService API key required. Use OSRM instead (use_osrm=True) or provide API key.")
        
        url = f"{self.ors_base_url}/directions/driving-car"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        body = {
            "coordinates": [[origin_lon, origin_lat], [dest_lon, dest_lat]],
            "geometry": True,
            "elevation": True
        }
        
        try:
            response = requests.post(url, json=body, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            route = data['routes'][0]
            segment = route['segments'][0]
            
            distance_m = route['distance']  # meters
            duration_s = route['duration']  # seconds
            
            # Calculate elevation gain/loss if available
            elevation_gain = None
            elevation_loss = None
            if 'elevation' in segment:
                elevations = segment['elevation']
                if len(elevations) > 1:
                    gains = [max(0, elevations[i] - elevations[i-1]) for i in range(1, len(elevations))]
                    losses = [max(0, elevations[i-1] - elevations[i]) for i in range(1, len(elevations))]
                    elevation_gain = sum(gains)
                    elevation_loss = sum(losses)
            
            geometry = route['geometry']['coordinates'] if 'geometry' in route else None
            
            return RouteInfo(
                distance_km=distance_m / 1000.0,
                duration_seconds=duration_s,
                duration_hours=duration_s / 3600.0,
                geometry=geometry,
                elevation_gain=elevation_gain,
                elevation_loss=elevation_loss
            )
            
        except requests.RequestException as e:
            raise ConnectionError(f"Failed to connect to OpenRouteService API: {str(e)}")
        except (KeyError, IndexError) as e:
            raise ValueError(f"Unexpected API response format: {str(e)}")
    
    def calculate_route(self,
                       origin_lat: float,
                       origin_lon: float,
                       dest_lat: float,
                       dest_lon: float) -> RouteInfo:
        """
        Calculate route (wrapper method)
        
        Args:
            origin_lat: Origin latitude
            origin_lon: Origin longitude
            dest_lat: Destination latitude
            dest_lon: Destination longitude
            
        Returns:
            RouteInfo object
        """
        if self.use_osrm:
            return self.calculate_distance_osrm(origin_lat, origin_lon, dest_lat, dest_lon)
        else:
            return self.calculate_distance_ors(origin_lat, origin_lon, dest_lat, dest_lon)
    
    def calculate_straight_line_distance(self,
                                        origin_lat: float,
                                        origin_lon: float,
                                        dest_lat: float,
                                        dest_lon: float) -> float:
        """
        Calculate straight-line (Haversine) distance
        
        Args:
            origin_lat: Origin latitude
            origin_lon: Origin longitude
            dest_lat: Destination latitude
            dest_lon: Destination longitude
            
        Returns:
            Distance in kilometers
        """
        from math import radians, sin, cos, sqrt, atan2
        
        # Haversine formula
        R = 6371  # Earth radius in km
        
        lat1, lon1 = radians(origin_lat), radians(origin_lon)
        lat2, lon2 = radians(dest_lat), radians(dest_lon)
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        return R * c


# Convenience function
def get_route_info(origin_lat: float, origin_lon: float, 
                   dest_lat: float, dest_lon: float,
                   use_osrm: bool = True) -> RouteInfo:
    """
    Convenience function to get route information
    
    Args:
        origin_lat: Origin latitude
        origin_lon: Origin longitude
        dest_lat: Destination latitude
        dest_lon: Destination longitude
        use_osrm: Use OSRM (free) or OpenRouteService (requires API key)
        
    Returns:
        RouteInfo object
    """
    calculator = DistanceCalculator(use_osrm=use_osrm)
    return calculator.calculate_route(origin_lat, origin_lon, dest_lat, dest_lon)

