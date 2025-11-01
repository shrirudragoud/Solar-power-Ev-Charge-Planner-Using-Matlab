# Indian Cities Guide - Solar EV Charging Planner

## ✅ API Support Confirmed

Both weather and routing APIs fully support Indian cities:

- **Open-Meteo Weather API**: ✅ Works with all Indian locations
- **OSRM Routing API**: ✅ Works with all Indian routes
- **No API keys required** for basic usage

## Quick Start for Indian Cities

### 1. Run the GUI
```bash
python run_gui.py
```

### 2. Select Your City
Use the "Or select Indian city" dropdown to quickly set coordinates for:
- Mumbai, Maharashtra
- Delhi
- Bangalore, Karnataka
- Hyderabad, Telangana
- Chennai, Tamil Nadu
- Kolkata, West Bengal
- Pune, Maharashtra
- Ahmedabad, Gujarat
- Jaipur, Rajasthan
- Surat, Gujarat

### 3. Configure Your Setup
- Solar panels: Number, wattage, efficiency
- Battery storage (optional)
- EV model selection
- Trip details (origin → destination)

### 4. Calculate
Click "Calculate Trip Plan" and view results!

## Popular Indian Routes

### Mumbai ↔ Pune
- **Distance**: ~146 km
- **Duration**: ~2 hours
- **Coordinates**:
  - Mumbai: 19.0760°N, 72.8777°E
  - Pune: 18.5204°N, 73.8567°E

### Delhi ↔ Agra
- **Distance**: ~202 km
- **Duration**: ~2.5 hours
- **Coordinates**:
  - Delhi: 28.6139°N, 77.2090°E
  - Agra: 27.1767°N, 78.0081°E

### Bangalore ↔ Chennai
- **Distance**: ~350 km
- **Duration**: ~5 hours
- **Coordinates**:
  - Bangalore: 12.9716°N, 77.5946°E
  - Chennai: 13.0827°N, 80.2707°E

## Weather Considerations for India

### Monsoon Season (June-September)
- **Higher cloud cover**: 70-90% typical
- **Lower solar generation**: 30-50% reduction
- **Plan accordingly**: Use forecast dates or increase buffer

### Summer (March-May)
- **Optimal solar**: Clear skies, high irradiance
- **Temperature effects**: Panel efficiency may decrease slightly

### Winter (November-February)
- **Good solar conditions**: Clear skies in most regions
- **Lower temperatures**: Better panel efficiency

### Current Weather Test Results
From recent tests:
- **Mumbai**: Avg temp 27°C, 45% cloud cover, 0-807 W/m² GHI
- **Delhi**: Avg temp 23°C, 14% cloud cover, 0-748 W/m² GHI
- **Bangalore**: Avg temp 23°C, 82% cloud cover, 0-942 W/m² GHI
- **Hyderabad**: Avg temp 25°C, 72% cloud cover, 0-715 W/m² GHI
- **Chennai**: Avg temp 28°C, 84% cloud cover, 0-830 W/m² GHI

## Timezone Settings

Always use **"Asia/Kolkata"** for Indian Standard Time (IST).

This ensures:
- Correct sunrise/sunset times
- Accurate hourly solar generation calculations
- Proper time-based energy balance simulations

## Solar Panel Recommendations for India

### Optimal Tilt Angles
- **Mumbai**: ~19° (latitude-based)
- **Delhi**: ~29°
- **Bangalore**: ~13°
- **Hyderabad**: ~17°
- **Chennai**: ~13°
- **Kolkata**: ~23°
- **Pune**: ~19°

### Seasonal Adjustments
- **Summer (pre-monsoon)**: Latitude - 10° to 15°
- **Winter**: Latitude + 10° to 15°
- **Monsoon**: Reduce tilt by 10-15° (lower is better for rain)

### Azimuth (Direction)
- **Northern India**: Face South (180°)
- **Southern India**: Face North (0°) or slightly East (90°)
- **Optimal**: Usually South-facing in most of India

## Example Calculation: Mumbai to Pune

### Input Example
1. **Solar System**: 10 panels × 400W = 4kW
2. **Battery**: 13.5 kWh (optional)
3. **EV**: Tesla Model 3 Standard (60 kWh, 0.15 kWh/km)
4. **Route**: Mumbai (19.0760, 72.8777) → Pune (18.5204, 73.8567)
5. **Date**: Today or forecast date

### Expected Results
- **Distance**: ~146 km
- **Energy Needed**: ~22-25 kWh
- **Solar Generation**: Varies by date/weather
- **Feasibility**: Depends on solar panel capacity and weather

## Troubleshooting for Indian Locations

### "No weather data" error
- ✅ Check coordinates (use decimal degrees)
- ✅ Verify date is not too far in future
- ✅ Ensure timezone is "Asia/Kolkata"
- ✅ Test internet connection

### "Route calculation failed"
- ✅ Verify coordinates are within India
- ✅ Check internet connection
- ✅ Try again (OSRM may have temporary limits)

### Low solar generation
- ✅ Check date (monsoon season has less sun)
- ✅ Verify panel tilt and azimuth settings
- ✅ Check weather forecast (cloud cover)
- ✅ Ensure timezone is correct

## Testing Your Setup

Run the test script to verify APIs work:

```bash
python test_indian_cities.py
```

This will test:
- Weather data for major Indian cities
- Routing between Indian cities
- API connectivity

## Additional Resources

- **Weather API**: https://open-meteo.com/
- **Routing API**: https://project-osrm.org/
- **Indian Timezone**: Asia/Kolkata (IST, UTC+5:30)
- **Coordinate Finder**: Use Google Maps to get lat/lon for any city

## Support

If you encounter issues with Indian cities:
1. Check internet connection
2. Verify coordinates are correct
3. Ensure date is valid
4. Test with `test_indian_cities.py` script
5. Try a different city to isolate the issue

