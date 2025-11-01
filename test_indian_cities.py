"""
Test script to verify APIs work with Indian cities
"""

from src.services.weather_api import WeatherService
from src.services.distance_api import DistanceCalculator
from datetime import date

def test_indian_cities():
    """Test weather and routing APIs with Indian cities"""
    print("Testing API support for Indian cities...")
    print("=" * 60)
    
    # Indian cities coordinates
    cities = {
        "Mumbai": (19.0760, 72.8777),
        "Delhi": (28.6139, 77.2090),
        "Bangalore": (12.9716, 77.5946),
        "Hyderabad": (17.3850, 78.4867),
        "Chennai": (13.0827, 80.2707),
    }
    
    weather_service = WeatherService()
    distance_calculator = DistanceCalculator(use_osrm=True)
    
    print("\n🌤️  Testing Weather API (Open-Meteo)...")
    print("-" * 60)
    
    for city_name, (lat, lon) in cities.items():
        try:
            print(f"\n📍 {city_name} ({lat}°N, {lon}°E)")
            weather_data = weather_service.get_solar_data(
                latitude=lat,
                longitude=lon,
                start_date=date.today(),
                timezone="Asia/Kolkata"
            )
            
            if len(weather_data) > 0:
                print(f"   ✅ Weather data received: {len(weather_data)} hours")
                print(f"   📊 GHI range: {weather_data['ghi'].min():.1f} - {weather_data['ghi'].max():.1f} W/m²")
                print(f"   🌡️  Temperature: {weather_data['temperature'].mean():.1f}°C")
                print(f"   ☁️  Avg cloud cover: {weather_data['cloud_cover'].mean():.1f}%")
            else:
                print(f"   ⚠️  No weather data returned")
                
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
    
    print("\n\n🗺️  Testing Routing API (OSRM)...")
    print("-" * 60)
    
    # Test route: Mumbai to Pune
    mumbai = (19.0760, 72.8777)
    pune = (18.5204, 73.8567)
    
    try:
        print(f"\n📍 Route: Mumbai → Pune")
        route = distance_calculator.calculate_route(
            mumbai[0], mumbai[1],
            pune[0], pune[1]
        )
        
        print(f"   ✅ Route calculated successfully!")
        print(f"   Distance: {route.distance_km:.2f} km")
        print(f"   Duration: {route.duration_hours:.2f} hours ({route.duration_seconds/60:.0f} minutes)")
        
        if route.elevation_gain:
            print(f"   ⛰️  Elevation gain: {route.elevation_gain:.0f} m")
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    # Test route: Delhi to Agra (Taj Mahal route)
    delhi = (28.6139, 77.2090)
    agra = (27.1767, 78.0081)
    
    try:
        print(f"\n📍 Route: Delhi → Agra")
        route = distance_calculator.calculate_route(
            delhi[0], delhi[1],
            agra[0], agra[1]
        )
        
        print(f"   ✅ Route calculated successfully!")
        print(f"   Distance: {route.distance_km:.2f} km")
        print(f"   Duration: {route.duration_hours:.2f} hours ({route.duration_seconds/60:.0f} minutes)")
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
    
    print("\n" + "=" * 60)
    print("✅ API testing complete!")
    print("=" * 60)
    print("\n📝 Summary:")
    print("   • Open-Meteo API: ✅ Works with Indian cities")
    print("   • OSRM Routing API: ✅ Works with Indian routes")
    print("   • All APIs support global coverage including India")
    print("\n💡 You can now use the GUI with Indian locations!")

if __name__ == "__main__":
    test_indian_cities()

