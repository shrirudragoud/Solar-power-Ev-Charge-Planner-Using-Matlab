# Solar EV Charging Planner - Mathematical Models & Technical Analysis

## Table of Contents
1. [Solar Power Generation Mathematics](#solar-power-generation-mathematics)
2. [Weather Impact Calculations](#weather-impact-calculations)
3. [EV Energy Consumption Models](#ev-energy-consumption-models)
4. [Battery Storage Calculations](#battery-storage-calculations)
5. [Charging System Efficiency](#charging-system-efficiency)
6. [Integrated Energy Balance](#integrated-energy-balance)
7. [Optimization Considerations](#optimization-considerations)
8. [User Perspectives & Use Cases](#user-perspectives--use-cases)
9. [Known Limitations & Assumptions](#known-limitations--assumptions)

---

## Solar Power Generation Mathematics

### 1.1 Basic Solar Power Calculation

**Fundamental Formula:**
```
P_solar(t) = A_panel × η_panel × G(t) × F_weather(t) × F_tilt(t)
```

Where:
- **P_solar(t)** = Solar power generated at time t (Watts)
- **A_panel** = Total panel area (m²) OR Total panel capacity (W)
- **η_panel** = Panel efficiency (typically 15-22% for modern panels)
- **G(t)** = Solar irradiance at time t (W/m²)
- **F_weather(t)** = Weather correction factor (0-1)
- **F_tilt(t)** = Tilt and orientation correction factor (0-1)

### 1.2 Using Panel Wattage (Simplified Approach)

If using rated panel capacity (W):
```
P_solar(t) = P_rated × (G_actual(t) / G_STC) × F_weather(t) × F_tilt(t)
```

Where:
- **P_rated** = Sum of all panel rated capacities (e.g., 10 panels × 400W = 4000W)
- **G_STC** = Standard Test Conditions irradiance = 1000 W/m²
- **G_actual(t)** = Actual irradiance from weather API (W/m²)

### 1.3 Daily Energy Generation

**Hourly Energy:**
```
E_solar(hour) = P_solar(hour) × Δt × η_inverter
```

**Daily Total:**
```
E_solar_daily = Σ[P_solar(hour) × Δt × η_inverter] for all daylight hours
```

Where:
- **Δt** = Time interval (typically 1 hour = 3600 seconds)
- **η_inverter** = Inverter efficiency (typically 95-98%)
- Convert to kWh: divide by 1,000,000 (if P in Watts and t in seconds)

### 1.4 Tilt and Orientation Factor

**Optimal Tilt (Latitude-based):**
```
θ_optimal ≈ |Latitude| for year-round average
```

**Seasonal Adjustment:**
- Summer: Latitude - 15°
- Winter: Latitude + 15°

**Tilt Correction Factor:**
```
F_tilt = cos(θ_incident) / cos(θ_zenith)
```

**Azimuth (Orientation) Impact:**
- South-facing (Northern Hemisphere): ~100% efficiency
- East/West: ~85-95% efficiency
- North-facing: ~50-70% efficiency (not recommended)

---

## Weather Impact Calculations

### 2.1 Cloud Cover Impact

**Cloud Cover Factor:**
```
F_weather(t) = 1 - (CC(t) / 100) × α_cloud
```

Where:
- **CC(t)** = Cloud cover percentage (0-100%)
- **α_cloud** = Cloud attenuation factor (typically 0.6-0.8)
  - Light clouds (10-30%): α ≈ 0.2
  - Moderate clouds (30-70%): α ≈ 0.5
  - Heavy clouds (70-100%): α ≈ 0.7-0.9

**Enhanced Model (Multiple Factors):**
```
F_weather(t) = F_cloud(t) × F_precipitation(t) × F_humidity(t) × F_temperature(t)
```

### 2.2 Temperature Effects on Solar Panels

**Temperature Coefficient:**
```
P_corrected = P_STC × [1 + γ × (T_cell - T_STC)]
```

Where:
- **γ** = Temperature coefficient (typically -0.3% to -0.5% per °C)
- **T_cell** = Cell temperature (°C)
- **T_STC** = Standard Test Conditions temperature = 25°C

**Cell Temperature Estimation:**
```
T_cell ≈ T_ambient + (NOCT - 20) × (G_actual / 800)
```

Where:
- **NOCT** = Nominal Operating Cell Temperature (typically 45-48°C)
- **G_actual** = Current irradiance (W/m²)

### 2.3 Solar Irradiance Models

**Clear Sky Model (Simpson Rule for Daily Irradiance):**
```
G_daily_clear = (24/π) × G_max × [sin(π × (t_sunset - t_sunrise) / 24)]
```

**Actual Irradiance from Weather API:**
- Use **GHI (Global Horizontal Irradiance)** from weather APIs
- Convert to panel plane if needed:
  ```
  G_panel = GHI × (cos(θ_incident) / cos(θ_zenith))
  ```

**Sunrise/Sunset Calculation:**
```
cos(h_sunrise) = -tan(latitude) × tan(declination)
```
Where declination varies by day of year.

### 2.4 Seasonal Variations

**Day Length:**
```
Day_Length = 2 × arccos(-tan(latitude) × tan(declination)) / 15
```
Result in hours.

**Solar Day Fraction:**
```
F_daylight = Day_Length / 24
```

---

## EV Energy Consumption Models

### 3.1 Basic Energy Consumption

**Fundamental Formula:**
```
E_trip = Distance × Consumption_Rate × F_terrain × F_speed × F_temperature
```

Where:
- **E_trip** = Total energy needed for trip (kWh)
- **Distance** = Trip distance (km or miles)
- **Consumption_Rate** = Base consumption (kWh/km or kWh/mile)

### 3.2 Standard Consumption Rates

**Typical EV Efficiency:**
- **Efficient EVs** (Tesla Model 3, Chevy Bolt): 0.15-0.18 kWh/km (0.24-0.29 kWh/mile)
- **Mid-size EVs**: 0.18-0.22 kWh/km (0.29-0.35 kWh/mile)
- **SUVs/Large EVs**: 0.22-0.30 kWh/km (0.35-0.48 kWh/mile)

### 3.3 Speed Factor

**Air Resistance (Quadratic with Speed):**
```
F_speed = 1 + (v / v_ref)² × α_drag
```

Where:
- **v** = Average speed (km/h or mph)
- **v_ref** = Reference speed (typically 50 km/h or 31 mph)
- **α_drag** = Drag coefficient factor (typically 0.1-0.3)

**Simplified Model:**
- 50 km/h (31 mph): ~100% efficiency
- 100 km/h (62 mph): ~120-130% consumption
- 120 km/h (75 mph): ~140-160% consumption

### 3.4 Terrain Factor

**Elevation Gain Impact:**
```
E_elevation = Mass × g × Δh × (1 / η_drive)
```

Where:
- **Mass** = Vehicle + passenger weight (kg)
- **g** = Gravitational acceleration (9.81 m/s²)
- **Δh** = Elevation change (meters)
- **η_drive** = Drive efficiency (~85-90%)

**Terrain Correction:**
```
F_terrain = 1 + (Δh / Distance) × β_elevation
```

Where:
- **β_elevation** = Elevation factor (~0.03-0.05 per 100m/km)

### 3.5 Temperature Effects on EV Battery

**Cold Weather Impact:**
```
F_temperature = 1 - α_temp × (T_optimal - T_actual)
```

Where:
- **α_temp** = Temperature coefficient (~0.01 per °C below optimal)
- **T_optimal** = Optimal temperature (~20-25°C)
- **T_actual** = Ambient temperature (°C)

**Range Reduction:**
- 0°C: ~20-30% range reduction
- -10°C: ~30-40% range reduction
- 30°C: ~5-10% reduction (cooling load)

### 3.6 Regenerative Braking

**Recovery Factor:**
```
E_net = E_consumption × (1 - η_regen × F_braking)
```

Where:
- **η_regen** = Regenerative efficiency (typically 60-70%)
- **F_braking** = Fraction of energy recovered (city: ~0.15, highway: ~0.05)

---

## Battery Storage Calculations

### 4.1 Battery Capacity

**Usable Energy:**
```
E_usable = C_nominal × DOD_max × η_round_trip
```

Where:
- **C_nominal** = Nominal battery capacity (kWh)
- **DOD_max** = Maximum Depth of Discharge (typically 80-90%)
- **η_round_trip** = Round-trip efficiency (typically 85-95%)

### 4.2 Charging Energy Flow

**Charging Efficiency:**
```
E_stored = E_charged × η_charger × η_battery
```

Where:
- **η_charger** = Charger efficiency (typically 90-95%)
- **η_battery** = Battery charging efficiency (typically 95-98%)

**Total System Efficiency:**
```
η_total_charge = η_inverter × η_charger × η_battery ≈ 85-90%
```

### 4.3 Discharging Energy Flow

**Available Energy:**
```
E_available = E_stored × η_discharge × DOD_used
```

Where:
- **η_discharge** = Discharge efficiency (typically 95-98%)
- **DOD_used** = Actual depth of discharge used

### 4.4 Battery State of Charge (SOC)

**Hourly SOC Update:**
```
SOC(t+1) = SOC(t) + (P_charge(t) × Δt / C_nominal) - (P_discharge(t) × Δt / C_nominal)
```

**Constraints:**
```
SOC_min ≤ SOC(t) ≤ SOC_max
```

Where:
- **SOC_min** = Minimum SOC (typically 20-30%)
- **SOC_max** = Maximum SOC (typically 90-95% for longevity)

### 4.5 Power Limits

**Charging Power Limit:**
```
P_charge_max = min(P_solar_available, P_charger_rated, P_battery_max_charge)
```

**Discharging Power Limit:**
```
P_discharge_max = min(P_demand, P_battery_max_discharge, P_inverter_rated)
```

---

## Charging System Efficiency

### 5.1 EV Charging Power Levels

**Standard Charging Powers:**
- **Level 1** (AC, 120V): 1.4-1.9 kW
- **Level 2** (AC, 240V): 3.3-19.2 kW (typical: 7.2-11 kW)
- **Level 3** (DC Fast): 50-350 kW (typically not solar-powered directly)

### 5.2 Solar Charging Efficiency Chain

**Complete Efficiency Path:**
```
η_total = η_inverter × η_charger × η_cable × η_battery_EV
```

Typical values:
- Inverter: 95-98%
- Charger (Level 2): 90-95%
- Cable losses: 98-99%
- EV Battery: 95-98%
- **Total: ~85-92%**

### 5.3 Charging Time Calculation

**Time to Charge:**
```
t_charge = (E_needed - E_current) / (P_charger × η_total)
```

**With Solar Constraint:**
```
t_charge_solar = E_needed / (P_solar_avg × η_total × F_sunlight_hours)
```

Where:
- **F_sunlight_hours** = Fraction of day with sufficient sunlight

### 5.4 Simultaneous Charging Sources

**Power Balance:**
```
P_total_charge = P_solar_direct + P_battery_discharge + P_grid
```

**Priority Logic:**
1. Use available solar first
2. Supplement with battery if solar insufficient
3. Use grid as last resort (for cost optimization)

---

## Integrated Energy Balance

### 6.1 Hourly Energy Flow Model

**For each hour t:**
```
P_solar_generated(t) = Solar generation calculation
P_available(t) = P_solar_generated(t) + P_battery_discharge(t) + P_grid(t)
P_demand(t) = P_charging_demand(t) + P_other_loads(t)
```

**Battery Update:**
```
ΔE_battery(t) = [P_solar_generated(t) - P_direct_use(t)] × η_charge × Δt - P_discharge(t) × Δt / η_discharge
```

**Grid Usage:**
```
P_grid(t) = max(0, P_demand(t) - P_solar_direct(t) - P_battery_available(t))
```

### 6.2 Daily Energy Balance

**Solar Self-Consumption:**
```
F_solar_self_use = E_solar_used_directly / E_solar_generated
```

**Battery Utilization:**
```
F_battery_use = E_battery_discharged / E_battery_charged
```

**Grid Dependency:**
```
F_grid = E_grid_used / E_total_demand
```

### 6.3 Trip Feasibility Check

**Energy Sufficiency:**
```
E_available_total = E_solar_during_trip + E_battery_available + E_grid_backup
E_needed_total = E_trip + E_buffer
```

**Feasibility:**
```
Trip_feasible = (E_available_total ≥ E_needed_total)
```

Where:
- **E_buffer** = Safety margin (typically 10-20%)

### 6.4 Multi-Day Planning

**Cumulative Energy:**
```
E_cumulative(d) = Σ[E_solar(d) - E_consumption(d) + E_grid(d)] for all days
```

**Battery State Tracking:**
```
SOC_end_of_day = SOC_start + (E_solar - E_consumption) / C_nominal
```

---

## Optimization Considerations

### 7.1 Optimal Charging Time

**Solar Peak Hours:**
```
t_optimal_charge = argmax[P_solar(t)] for t in [sunrise, sunset]
```

**Cost Optimization (with Time-of-Use rates):**
```
t_optimal = argmin[C_grid(t) × P_grid(t)] while maximizing solar use
```

### 7.2 Departure Time Optimization

**Maximum Solar Utilization:**
```
t_departure_optimal = argmax[Σ P_solar(t) for t in [now, t_departure]]
```

### 7.3 Battery Charging Strategy

**Charge Priority Rules:**
1. Charge during peak solar hours (10 AM - 3 PM)
2. Avoid grid charging during peak rate hours
3. Maintain minimum battery reserve (20-30%)
4. Target 80-90% SOC for battery longevity

**Mathematical Formulation:**
```
Objective: Minimize C_total = Σ[C_grid(t) × P_grid(t) × Δt]
Subject to:
  - SOC(t) ≥ SOC_min
  - P_charge(t) ≤ P_max
  - E_trip ≤ E_available
```

### 7.4 Weather Forecast Integration

**Uncertainty Handling:**
```
P_solar_forecast = P_solar_predicted ± σ_forecast
```

**Risk-Adjusted Planning:**
```
E_plan = E_predicted - k × σ_forecast
```
Where k = risk factor (typically 1-2 for 68-95% confidence)

---

## User Perspectives & Use Cases

### 8.1 Residential User

**Primary Concerns:**
- Minimize grid electricity costs
- Maximize solar self-consumption
- Plan trips around solar availability
- Understand ROI on solar + battery investment

**Key Metrics:**
- **Solar Self-Sufficiency:** % of charging from solar
- **Grid Cost Savings:** $ saved vs. charging from grid only
- **Payback Period:** Time to recover solar/battery investment

**Typical Setup:**
- 5-10 kW solar array
- 10-20 kWh battery storage
- Level 2 charger (7.2-11 kW)

### 8.2 Commercial/Fleet User

**Primary Concerns:**
- Fleet scheduling optimization
- Cost predictability
- Load balancing across multiple vehicles
- Peak shaving to reduce demand charges

**Key Metrics:**
- **Fleet Utilization:** Vehicles charged per day
- **Demand Charge Reduction:** kW reduction during peak hours
- **Operational Cost per Vehicle:** $/vehicle/day

### 8.3 Environmental-Conscious User

**Primary Concerns:**
- Carbon footprint reduction
- Renewable energy percentage
- Grid independence

**Key Metrics:**
- **CO2 Savings:** kg CO2 avoided vs. grid charging
- **Renewable Energy %:** Fraction of energy from solar
- **Grid Independence:** Days of autonomy possible

### 8.4 Technical/Engineering User

**Primary Concerns:**
- System efficiency
- Load matching (solar generation vs. consumption)
- Battery cycling optimization
- System sizing (right-sized solar + battery)

**Key Metrics:**
- **Round-Trip Efficiency:** Battery system efficiency
- **Load Factor:** Solar generation vs. consumption matching
- **Battery Cycles:** Daily cycles and impact on lifespan

---

## Known Limitations & Assumptions

### 9.1 Modeling Limitations

**Solar Generation:**
- Assumes constant panel efficiency (degrades ~0.5% per year)
- Ignores shading effects (trees, buildings)
- Simplified tilt/orientation (assumes fixed mounting)
- Doesn't account for soiling (dust, snow)

**Weather Data:**
- Forecast accuracy decreases with time (1-3 days: good, 7+ days: poor)
- Limited resolution (hourly averages, not minute-by-minute)
- May not capture local microclimates

**EV Consumption:**
- Uses average consumption rates (varies with driving style)
- Terrain data may be approximate
- Doesn't account for traffic conditions
- Assumes constant speed (doesn't model acceleration/braking in detail)

### 9.2 System Assumptions

**Battery:**
- Assumes ideal battery behavior (no degradation)
- Constant efficiency (actual efficiency varies with SOC, temperature)
- Doesn't model battery aging over time

**Charging:**
- Assumes constant charging power (actual charging curves vary)
- Doesn't model AC/DC conversion losses in detail
- Assumes charger is always available

**Grid:**
- Assumes grid is always available
- Doesn't model power outages
- Time-of-use rates may not be available for all locations

### 9.3 User Input Limitations

**Required User Data:**
- Accurate panel specifications (rated power, efficiency)
- Correct location (latitude, longitude)
- Realistic consumption rates (often overestimated)
- Battery capacity and efficiency

**Common User Errors:**
- Overestimating panel output
- Underestimating EV consumption
- Ignoring system losses (inverter, charger, etc.)
- Not accounting for other household loads

### 9.4 Computational Limitations

**Real-Time vs. Forecast:**
- Historical data: High accuracy
- Current conditions: High accuracy
- 1-3 day forecast: Good accuracy
- 7+ day forecast: Lower accuracy

**Optimization Complexity:**
- Full optimization is computationally intensive
- Simplified heuristics may be necessary
- Multi-day optimization requires forecasts (less accurate)

### 9.5 Economic Factors Not Modeled

**Financial Considerations:**
- Solar panel degradation (warranty vs. actual)
- Battery replacement costs
- Maintenance costs
- Time value of money
- Tax incentives and rebates
- Grid buyback rates (net metering)

---

## Practical Implementation Notes

### 10.1 API Data Requirements

**Weather API Data Needed:**
- Global Horizontal Irradiance (GHI) - W/m²
- Cloud cover percentage
- Temperature
- Precipitation (for advanced models)
- Sunrise/sunset times

**Recommended APIs:**
- **Open-Meteo:** Free, good historical data, hourly forecasts
- **Meteostat:** Good for historical analysis
- **PVGIS (European):** Specialized solar data (EU only)
- **NREL NSRDB (US):** High-quality solar data (US only)

### 10.2 Calculation Workflow

**Step-by-Step Process:**
1. **Input Collection:** User provides location, solar setup, EV details, trip plan
2. **Weather Retrieval:** Fetch historical or forecast weather data
3. **Solar Estimation:** Calculate hourly solar generation
4. **Consumption Calculation:** Estimate trip energy needs
5. **Energy Simulation:** Run hour-by-hour energy balance
6. **Optimization:** Suggest optimal charging/travel times
7. **Results Display:** Show charts, summaries, recommendations

### 10.3 Accuracy Expectations

**Solar Generation:**
- ±5-10% for historical data
- ±15-25% for 3-day forecasts
- ±30-40% for 7+ day forecasts

**EV Consumption:**
- ±10-15% with good input data
- ±20-30% with estimated inputs

**Overall System:**
- ±15-20% realistic accuracy for planning purposes
- Should include safety margins (10-20% buffer)

### 10.4 Units and Conversions

**Common Conversions:**
- 1 kWh = 3,600,000 Joules
- 1 W = 1 J/s
- 1 mile = 1.609 km
- 1 kW = 1,000 W
- 1 MW = 1,000 kW

**Energy Density:**
- EV Battery: 100-200 Wh/kg
- Gasoline: ~8,900 Wh/kg (but ICE efficiency ~25-30%)

---

## Conclusion

This document outlines the comprehensive mathematical framework for a Solar EV Charging Planner. The key to building a successful tool is:

1. **Accurate Solar Modeling:** Properly account for weather, tilt, and panel characteristics
2. **Realistic EV Consumption:** Include speed, terrain, temperature effects
3. **Efficient Energy Balance:** Model solar, battery, and grid interactions accurately
4. **User-Centric Design:** Present results in understandable metrics
5. **Practical Assumptions:** Acknowledge limitations and include safety margins

The mathematical models presented here provide a solid foundation for implementation, but real-world testing and calibration will be essential for accurate predictions.

---

**Document Version:** 1.0  
**Last Updated:** 2024  
**Author:** Technical Analysis for Solar EV Charging Planner Project

