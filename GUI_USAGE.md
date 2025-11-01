# GUI Usage Guide - Solar EV Charging Planner

## Running the GUI Application

### Quick Start

```bash
python run_gui.py
```

Or if you have PyQt6 installed directly:

```bash
python -m src.gui.main_window
```

## Features

### 1. Input Tab
The GUI provides easy-to-use input fields for:

#### Solar Panel System
- **Number of Panels**: 1-1000 panels
- **Panel Wattage**: 50-5000W per panel
- **Panel Efficiency**: 10-30%
- **Inverter Efficiency**: 80-100%
- **Tilt Angle**: 0-90° (angle from horizontal)
- **Azimuth**: 0-360° (180° = South-facing in Northern Hemisphere)

#### Battery Storage System (Optional)
- **Battery Capacity**: 0-1000 kWh
- **Round-Trip Efficiency**: 50-100%
- **Current State of Charge**: 0-100%

#### Electric Vehicle
- **EV Model**: Select from 30+ pre-loaded EV models
- **Current EV State of Charge**: 0-100%
- **Charger Power**: 1-50 kW (Level 1/2 charger rating)

#### Home Location
- **City Preset**: Quick selection for major Indian cities:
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
- **Manual Coordinates**: Enter latitude/longitude directly
- **Timezone**: Defaults to "Asia/Kolkata" for India

#### Trip Details
- **Origin & Destination**: Enter latitude/longitude
- **Calculation Date**: Select date for solar calculation
- **Departure Time**: When the trip starts
- **Average Speed**: Expected driving speed (km/h)

### 2. Results Tab
Displays comprehensive trip planning results:
- Trip distance and duration
- Energy requirements breakdown
- Solar generation statistics
- Energy balance (solar/battery/grid)
- Trip feasibility assessment
- EV specifications

## Indian Cities Support

### Weather Data
✅ **Open-Meteo API** supports Indian cities globally
- Provides accurate weather forecasts for all Indian locations
- No API key required
- Includes cloud cover, temperature, and solar irradiance data

### Routing Data
✅ **OSRM** routing service supports India
- Calculates accurate distances and routes
- No API key required
- Works with Indian addresses and coordinates

## Example: Mumbai to Pune Trip

1. **Select City Preset**: Choose "Mumbai" from dropdown
2. **Set Destination**: 
   - Destination Lat: 18.5204
   - Destination Lon: 73.8567 (Pune)
3. **Configure Solar System**: 
   - 10 panels, 400W each
   - 18% efficiency
4. **Set EV**: Choose your EV model (e.g., "Tesla Model 3 Standard")
5. **Click "Calculate Trip Plan"**
6. **View Results**: Switch to Results tab to see:
   - Route distance (~150 km Mumbai-Pune)
   - Energy needed
   - Solar generation capacity
   - Feasibility analysis

## Tips for Indian Locations

1. **Timezone**: Always use "Asia/Kolkata" for Indian Standard Time
2. **Coordinates**: Use decimal degrees format (e.g., 19.0760°N, 72.8777°E for Mumbai)
3. **Solar Tilt**: 
   - Optimal tilt ≈ latitude (e.g., ~19° for Mumbai)
   - Adjust for monsoon season: reduce by 10-15°
4. **Monsoon Consideration**: 
   - Cloud cover will be higher during monsoon (June-September)
   - Solar generation will be lower
   - Plan accordingly or use forecast dates

## Troubleshooting

### GUI Won't Start
- Ensure PyQt6 is installed: `pip install PyQt6`
- Check Python version: Requires Python 3.8+

### No Weather Data
- Check internet connection
- Verify coordinates are correct (latitude: -90 to 90, longitude: -180 to 180)
- Try using today's date (weather API works best for current dates)

### Calculation Errors
- Check all required fields are filled
- Verify coordinates are valid
- Ensure battery capacity > 0 if battery system is enabled

### Slow Calculations
- Route calculation may take 5-10 seconds (API call)
- Weather data fetch may take 3-5 seconds
- Progress bar shows calculation is running

## Keyboard Shortcuts

- **Tab**: Navigate between fields
- **Enter**: Triggers Calculate button (when focused)
- **Ctrl+Q**: Quit application (on Linux/Mac)
- **Alt+F4**: Close window (Windows)

## Exporting Results

Currently, results are displayed in the GUI. Future versions may include:
- Export to CSV
- Export to PDF report
- Save/load configurations

## Customization

You can modify `src/gui/main_window.py` to:
- Add more Indian cities to the preset list
- Change default values
- Add custom EV models
- Modify the UI layout

