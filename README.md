# Solar EV Charging Planner

<div align="center">

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-production-brightgreen.svg)

**An integrated MATLAB-Python simulation framework for solar-powered electric vehicle charging planning and energy management optimization**

</div>

---

## 📸 UI & Simulation Overview

<div align="center">

### MATLAB Simulation Interface

![MATLAB Simulation](simulation.png)

*MATLAB simulation environment for configuration validation and baseline generation*

### Python GUI Application

![Python GUI Application](image.PNG)

*PyQt6-based graphical user interface for real-time trip planning and energy analysis*

</div>

---

##  Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [MATLAB Simulation](#matlab-simulation)
- [Python Application](#python-application)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Technical Documentation](#technical-documentation)
- [Project Structure](#project-structure)
- [API Integration](#api-integration)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

This project presents a comprehensive **hybrid simulation framework** combining MATLAB numerical analysis with Python application development for solar-powered electric vehicle (EV) charging optimization. The system employs a two-stage approach:

1. **MATLAB Simulation Stage**: Performs detailed numerical simulations to establish baseline configurations, validate mathematical models, and generate reference datasets for solar panel performance, battery behavior, and energy flow patterns.

2. **Python Application Stage**: Utilizes validated data from MATLAB simulations to provide real-time planning capabilities, user-friendly interfaces, and integration with external APIs for weather and routing data.

### Key Objectives

- Optimize solar energy utilization for EV charging systems
- Provide accurate trip planning based on available renewable energy
- Enable real-time energy balance simulation and visualization
- Support decision-making for solar installation sizing and EV scheduling

---

##  Architecture

### System Workflow

```
┌─────────────────────────────────────────────────────────────────┐
│                    MATLAB SIMULATION LAYER                       │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  • Solar Panel Configuration Analysis                    │  │
│  │  • Battery Storage System Modeling                       │  │
│  │  • Energy Flow Simulation & Validation                   │  │
│  │  • Efficiency Parameter Calibration                      │  │
│  │  • Baseline Dataset Generation                           │  │
│  └──────────────────────────────────────────────────────────┘  │
│                           ↓                                      │
│              [Validated Configuration Data]                     │
│                           ↓                                      │
└─────────────────────────────────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│                     PYTHON APPLICATION LAYER                     │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  • Real-time Weather API Integration (Open-Meteo)         │  │
│  │  • Route Calculation (OSRM/OpenRouteService)              │  │
│  │  • User Interface (PyQt6)                                │  │
│  │  • Energy Balance Simulation                             │  │
│  │  • Visualization & Reporting                             │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

### MATLAB Simulation Interface

The MATLAB simulation layer performs comprehensive system modeling and validation:

![MATLAB Simulation](simulation.png)

**Key MATLAB Components:**

- **Solar Array Modeling**: Validates panel configurations, tilt/orientation optimization, and irradiance calculations
- **Battery System Analysis**: Models charge/discharge cycles, efficiency curves, and state-of-charge (SOC) behavior
- **Energy Flow Simulation**: Validates hourly energy balance calculations and charging window optimization
- **Parameter Calibration**: Establishes baseline efficiency factors, loss coefficients, and system performance metrics

### Python Application Interface

The Python application provides the operational interface for real-world planning:

![Python GUI Application](image.PNG)

**Key Features:**

- Modern PyQt6-based graphical user interface
- Real-time weather data integration
- Comprehensive trip planning and energy analysis
- Interactive visualization with Matplotlib
- Data persistence and configuration management

---

## 📊 MATLAB Simulation

### Purpose

The MATLAB simulation environment serves as the **validation and calibration stage** for the system. It provides:

1. **Mathematical Model Validation**: Confirms accuracy of solar generation, battery behavior, and energy conversion models
2. **Configuration Database**: Generates reference datasets for known panel configurations and system setups
3. **Performance Baselines**: Establishes average performance metrics under standard conditions
4. **Parameter Optimization**: Determines optimal efficiency values, loss coefficients, and calibration factors

### Simulation Components

#### Solar Panel Configuration Analysis
```matlab
% Example: Solar array performance simulation
% Validates panel configurations and generates reference data
```

- Panel efficiency characterization
- Tilt and azimuth optimization
- Irradiance-to-power conversion validation
- Temperature coefficient analysis

#### Battery Storage Modeling
```matlab
% Example: Battery charge/discharge cycle simulation
% Generates SOC profiles and efficiency curves
```

- Charge/discharge efficiency curves
- State-of-charge (SOC) tracking algorithms
- Depth-of-discharge (DOD) limits
- Round-trip efficiency calibration

#### Energy Flow Simulation
```matlab
% Example: Hourly energy balance simulation
% Validates charging window calculations
```

- Solar-to-EV direct charging
- Battery charge/discharge scheduling
- Grid supplementation logic
- Energy loss accounting

### Output Data

The MATLAB simulation generates structured datasets including:

- **Reference Configurations**: Validated panel counts, wattages, and orientations
- **Efficiency Parameters**: Calibrated efficiency values for panels, inverters, batteries, and chargers
- **Performance Baselines**: Average generation profiles, charging rates, and system losses
- **Validation Metrics**: Model accuracy indicators and confidence intervals

---

##  Python Application

The Python application utilizes validated data from MATLAB simulations to provide real-time planning capabilities.

### Core Functionality

1. **Real-Time Weather Integration**: Fetches current and forecast weather data from Open-Meteo API
2. **Route Calculation**: Determines trip distance, duration, and elevation using OSRM/OpenRouteService
3. **Energy Simulation**: Performs hour-by-hour energy balance calculations using MATLAB-validated models
4. **User Interface**: Provides intuitive GUI for input configuration and results visualization

### Key Modules

#### Solar Calculator
- Implements MATLAB-validated solar generation models
- Integrates real-time weather data (irradiance, cloud cover, temperature)
- Calculates hourly power generation with tilt/orientation factors

#### Energy Simulator
- Simulates energy flow: Solar → Battery → EV → Grid
- Implements validated charging priorities and efficiency chains
- Provides feasibility analysis and optimization suggestions

#### EV Consumption Calculator
- Calculates trip energy requirements based on distance, speed, terrain
- Accounts for temperature effects and regenerative braking
- Uses validated consumption models from MATLAB baseline

---

##  Features

### Planning Capabilities

-  **Solar Power Estimation**: Hourly generation based on weather and panel configuration
-  **EV Energy Calculation**: Trip energy needs with speed, terrain, and temperature factors
-  **Battery Management**: Optimal charge/discharge scheduling
-  **Grid Integration**: Intelligent grid supplementation when solar insufficient
-  **Feasibility Analysis**: Trip completion assessment with energy balance verification

### User Interface

-  **Modern GUI**: PyQt6-based interface with multi-page navigation
-  **Data Persistence**: Save/load configurations automatically
-  **Real-Time Visualization**: Interactive charts for energy flow and weather
-  **City Name Support**: Automatic geocoding for 1000+ cities worldwide
-  **Indian Cities Optimized**: Specialized support for Indian locations

### Data Integration

-  **Weather API**: Open-Meteo integration for global weather data
-  **Routing API**: OSRM (free) or OpenRouteService for distance calculation
-  **Geocoding**: Nominatim (OpenStreetMap) for city-to-coordinates conversion

---

## 🚀 Installation

### Prerequisites

- **Python 3.8+** (3.10 or higher recommended)
- **MATLAB R2020a+** (for simulation validation - optional for basic usage)
- **pip** (Python package manager)
- **Git** (for cloning repository)

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/solar-ev-charging-planner.git
cd solar-ev-charging-planner
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure (Optional)

```bash
# Copy example configuration
cp config.example.ini config.ini

# Edit config.ini if you have OpenRouteService API key
# (OSRM works without API key, so this is optional)
```

### Step 5: Run MATLAB Simulations (Optional)

For full system validation and baseline generation:

```matlab
% Navigate to MATLAB simulation directory
cd matlab_simulations/

% Run configuration validation
run solar_config_validation.m

% Run battery system modeling
run battery_modeling.m

% Run energy flow simulation
run energy_simulation.m
```

**Note**: Python application can run independently using default validated parameters. MATLAB simulations are recommended for custom configurations or system validation.

---

## 💻 Usage

### GUI Application (Recommended)

Launch the graphical user interface:

```bash
python run_gui.py
```

#### GUI Workflow

1. **Configure Solar System**
   - Enter number of panels and wattage
   - Set tilt angle and azimuth (optional)
   - Specify panel and inverter efficiencies

2. **Configure Battery System** (Optional)
   - Set battery capacity (kWh)
   - Configure round-trip efficiency and DOD limits
   - Set current state of charge

3. **Select EV**
   - Choose from 30+ EV models or enter custom specifications
   - Set current SOC and charger power rating

4. **Set Home Location**
   - Enter city name (automatically geocoded) or coordinates
   - Set timezone

5. **Plan Trip**
   - Enter origin and destination cities
   - Select departure date and time
   - Set average speed

6. **View Results**
   - Energy summary with solar/grid percentages
   - Interactive charts (weather, energy flow over time)
   - Detailed breakdown (trip info, charging window, efficiency)

### Command-Line Interface

```python
from src.main import SolarEVPlanner
from src.input.user_input import UserConfiguration, SolarSystemInput, \
    BatterySystemInput, EVInput, LocationInput, TripInput
from datetime import date, datetime

# Create configuration
config = UserConfiguration(
    solar_system=SolarSystemInput(
        num_panels=10,
        panel_wattage=400,
        tilt_angle=30,
        azimuth=180
    ),
    battery_system=BatterySystemInput(
        capacity_kwh=13.5,
        round_trip_efficiency=0.90,
        current_soc=0.50
    ),
    ev=EVInput(
        ev_model="Tesla Model 3 Standard",
        current_soc=0.80,
        charger_power_kw=7.2
    ),
    home_location=LocationInput(
        latitude=19.0760,
        longitude=72.8777,
        timezone="Asia/Kolkata"
    ),
    trip=TripInput(
        origin_latitude=19.0760,
        origin_longitude=72.8777,
        destination_latitude=18.5204,
        destination_longitude=73.8567,
        departure_datetime=datetime(2024, 11, 15, 10, 0)
    ),
    calculation_date=date(2024, 11, 15)
)

# Initialize planner
planner = SolarEVPlanner()

# Execute planning
results = planner.plan_trip(config)

# Display results
if results['success']:
    print(f"Energy Needed: {results['energy_requirements']['net_energy_kwh']:.2f} kWh")
    print(f"Solar Generated: {results['solar_generation']['total_energy_kwh']:.2f} kWh")
    print(f"Grid Needed: {results['charging_window']['grid_needed_kwh']:.2f} kWh")
    print(f"{results['energy_balance']['feasibility_message']}")
```

---

##  Technical Documentation

### Mathematical Models

The system implements comprehensive mathematical models for:

- **Solar Power Generation**: Irradiance calculations, weather impacts, tilt/orientation factors, temperature coefficients
- **EV Energy Consumption**: Speed-dependent consumption, terrain effects, temperature impacts, regenerative braking
- **Battery Storage**: Charge/discharge efficiency, SOC tracking, DOD limits, round-trip losses
- **Energy Balance**: Multi-source prioritization, efficiency chains, loss accounting

For detailed mathematical documentation, see:
- [`Solar_EV_Charging_Math_and_Technical_Analysis.md`](Solar_EV_Charging_Math_and_Technical_Analysis.md)

### MATLAB-Python Integration

#### Data Flow

1. **MATLAB Simulation** generates validated configuration datasets
2. **Python Application** loads baseline parameters from MATLAB outputs
3. **Real-time Data** (weather, routes) integrated with validated models
4. **Results** validated against MATLAB baseline expectations

#### Validation Workflow

```python
# Example: Using MATLAB-validated parameters
from src.calculations.solar_calculator import SolarCalculator

# Load MATLAB-validated efficiency factors
matlab_efficiencies = load_matlab_config('solar_config_validation.mat')

# Apply to Python calculations
calculator = SolarCalculator(
    panel_efficiency=matlab_efficiencies['panel_efficiency'],
    inverter_efficiency=matlab_efficiencies['inverter_efficiency']
)
```

### API Documentation

#### Weather API (Open-Meteo)
- **Endpoint**: `https://api.open-meteo.com/v1/forecast`
- **Data**: Solar irradiance, cloud cover, temperature (hourly)
- **Coverage**: Global, including all Indian cities
- **Rate Limits**: Free tier, no API key required

#### Routing API (OSRM)
- **Endpoint**: `http://router.project-osrm.org/route/v1/driving/`
- **Data**: Distance, duration, route geometry
- **Coverage**: Global routing, tested for Indian routes
- **Rate Limits**: Public instance, reasonable use policy

---

## 📁 Project Structure

```
Solar Ev power Planner/
├── src/                          # Python application source
│   ├── __init__.py
│   ├── main.py                   # Main orchestration
│   ├── models/
│   │   ├── ev_models.py          # EV database (30+ models)
│   ├── input/
│   │   └── user_input.py         # Input handling & validation
│   ├── services/
│   │   ├── weather_api.py        # Open-Meteo integration
│   │   ├── distance_api.py       # OSRM/OpenRouteService
│   │   └── geocoding_api.py      # Nominatim geocoding
│   ├── calculations/
│   │   ├── solar_calculator.py   # Solar generation models
│   │   ├── ev_consumption.py    # EV energy calculations
│   │   ├── energy_simulator.py  # Energy balance simulation
│   │   └── charging_window_calculator.py
│   ├── gui/
│   │   └── modern_ui.py          # PyQt6 GUI application
│   └── utils/
│       └── datetime_utils.py     # Timezone utilities
├── matlab_simulations/           # MATLAB simulation scripts (optional)
│   ├── solar_config_validation.m
│   ├── battery_modeling.m
│   └── energy_simulation.m
├── docs/                         # Documentation
│   ├── Solar_EV_Charging_Math_and_Technical_Analysis.md
│   ├── FEASIBILITY_EXPLANATION.md
│   └── GUI_USAGE.md
├── requirements.txt              # Python dependencies
├── config.example.ini            # Configuration template
├── run_gui.py                    # GUI entry point
├── example_usage.py              # CLI example
├── image.PNG                     # GUI screenshot
├── simulation.png                # MATLAB simulation screenshot
└── README.md                     # This file
```

---

## 🔌 API Integration

### Weather Data
- **Provider**: Open-Meteo (https://open-meteo.com/)
- **Features**: Historical and forecast data, global coverage
- **Usage**: No API key required
- **Data Points**: Hourly irradiance, cloud cover, temperature

### Routing Services
- **Primary**: OSRM (Open Source Routing Machine)
  - No API key required
  - Global coverage including India
- **Alternative**: OpenRouteService
  - Requires API key (free tier available)
  - Enhanced features (elevation, isochrones)

### Geocoding
- **Provider**: Nominatim (OpenStreetMap)
- **Features**: City name to coordinates conversion
- **Usage**: No API key required
- **Coverage**: Global, supports Indian cities

---

## 🧪 Testing

### MATLAB Simulation Validation

```matlab
% Validate solar generation model
results = validate_solar_model(config);
assert(results.accuracy > 0.95, 'Model accuracy insufficient');

% Validate battery efficiency
battery_results = validate_battery_model(config);
assert(battery_results.efficiency_error < 0.02, 'Battery model error too high');
```

### Python Application Testing

```bash
# Run example with test data
python example_usage.py

# Test Indian cities
python test_indian_cities.py

# GUI functionality test
python run_gui.py
```

---


### Development Setup

```bash
# Install development dependencies
pip install -r requirements-dev.txt

# Run linting
pylint src/

# Run tests
pytest tests/
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 📞 Contact & Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/solar-ev-charging-planner/issues)
- **Documentation**: See `docs/` directory for detailed technical documentation
- **Questions**: Open a discussion on GitHub

---

## 🙏 Acknowledgments

- **Open-Meteo** for free weather API services
- **OSRM Project** for open-source routing
- **OpenStreetMap** for geocoding services
- **PyQt6** community for excellent GUI framework
- **MATLAB** MathWorks for simulation environment

---

## 📖 References

- **Mathematical Models**: [`Solar_EV_Charging_Math_and_Technical_Analysis.md`](Solar_EV_Charging_Math_and_Technical_Analysis.md)
- **Project Plan**: [`project plan.md`](project%20plan.md)
- **Feasibility Explanation**: [`FEASIBILITY_EXPLANATION.md`](FEASIBILITY_EXPLANATION.md)
- **Weather API**: https://open-meteo.com/
- **Routing API**: https://project-osrm.org/
- **Geocoding API**: https://nominatim.org/

---

<div align="center">



*Optimizing renewable energy for sustainable transportation*

</div>
