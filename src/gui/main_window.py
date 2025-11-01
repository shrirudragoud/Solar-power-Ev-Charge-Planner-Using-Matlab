"""
PyQt6 GUI for Solar EV Charging Planner
Main application window - Simplified and user-friendly
"""

import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton,
                             QTextEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QGroupBox,
                             QTabWidget, QMessageBox, QProgressBar, QDateTimeEdit,
                             QScrollArea, QGridLayout, QSplitter, QFrame)
from PyQt6.QtCore import Qt, QDate, QThread, pyqtSignal, QDateTime
from PyQt6.QtGui import QFont
from datetime import date, datetime

from src.main import SolarEVPlanner
from src.input.user_input import (
    UserConfiguration, SolarSystemInput, BatterySystemInput,
    EVInput, LocationInput, TripInput
)
from src.models.ev_models import list_ev_models


class CalculationThread(QThread):
    """Thread for running calculations without blocking GUI"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, user_config: UserConfiguration):
        super().__init__()
        self.user_config = user_config
        
    def run(self):
        try:
            planner = SolarEVPlanner()
            results = planner.plan_trip(self.user_config)
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Solar EV Charging Planner")
        self.setGeometry(100, 100, 1400, 900)
        
        # Central widget with splitter
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left panel - Inputs
        input_panel = self.create_input_panel()
        splitter.addWidget(input_panel)
        
        # Right panel - Results
        results_panel = self.create_results_panel()
        splitter.addWidget(results_panel)
        
        # Set splitter proportions (40% inputs, 60% results)
        splitter.setSizes([560, 840])
        
        # Status bar
        self.statusBar().showMessage("Ready - Enter your details and click Calculate")
        
        # Calculation thread
        self.calc_thread = None
        
    def create_input_panel(self):
        """Create left input panel"""
        panel = QWidget()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Title
        title = QLabel("Solar EV Charging Planner")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Scroll area for inputs
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout()
        scroll_content.setLayout(scroll_layout)
        
        # Solar System
        solar_group = self.create_group("Solar Panel System", [
            ("Number of Panels", "spin", "num_panels", 1, 1000, 10),
            ("Panel Wattage (W)", "double", "panel_wattage", 50, 5000, 400),
            ("Panel Efficiency (%)", "double", "panel_efficiency", 10, 30, 18, 1),
            ("Inverter Efficiency (%)", "double", "inverter_efficiency", 80, 100, 96, 1),
            ("Tilt Angle (°)", "double", "tilt_angle", 0, 90, 30, 1),
            ("Azimuth - Direction (°)", "double", "azimuth", 0, 360, 180, 1),
        ])
        scroll_layout.addWidget(solar_group)
        
        # Battery System
        battery_group = self.create_group("Battery Storage (Optional)", [
            ("Battery Capacity (kWh)", "double", "battery_capacity", 0, 1000, 13.5, 1),
            ("Round-Trip Efficiency (%)", "double", "battery_efficiency", 50, 100, 90, 1),
            ("Current Charge (%)", "double", "battery_soc", 0, 100, 50, 1),
        ])
        scroll_layout.addWidget(battery_group)
        
        # EV Selection
        ev_group = QGroupBox("Electric Vehicle")
        ev_layout = QGridLayout()
        ev_group.setLayout(ev_layout)
        
        ev_layout.addWidget(QLabel("EV Model:"), 0, 0)
        self.ev_model = QComboBox()
        self.ev_model.addItems(list_ev_models())
        self.ev_model.setCurrentText("Tesla Model 3 Standard")
        ev_layout.addWidget(self.ev_model, 0, 1)
        
        ev_layout.addWidget(QLabel("EV Current Charge (%):"), 1, 0)
        self.ev_soc = QDoubleSpinBox()
        self.ev_soc.setRange(0, 100)
        self.ev_soc.setValue(80)
        self.ev_soc.setSuffix(" %")
        self.ev_soc.setDecimals(1)
        ev_layout.addWidget(self.ev_soc, 1, 1)
        
        ev_layout.addWidget(QLabel("Charger Power (kW):"), 2, 0)
        self.charger_power = QDoubleSpinBox()
        self.charger_power.setRange(1, 50)
        self.charger_power.setValue(7.2)
        self.charger_power.setSuffix(" kW")
        self.charger_power.setDecimals(1)
        ev_layout.addWidget(self.charger_power, 2, 1)
        
        scroll_layout.addWidget(ev_group)
        
        # Location
        location_group = QGroupBox("Location")
        location_layout = QGridLayout()
        location_group.setLayout(location_layout)
        
        location_layout.addWidget(QLabel("Select City:"), 0, 0)
        self.city_preset = QComboBox()
        self.city_preset.addItems([
            "Custom",
            "Mumbai, Maharashtra (19.0760°N, 72.8777°E)",
            "Delhi (28.6139°N, 77.2090°E)",
            "Bangalore, Karnataka (12.9716°N, 77.5946°E)",
            "Hyderabad, Telangana (17.3850°N, 78.4867°E)",
            "Chennai, Tamil Nadu (13.0827°N, 80.2707°E)",
            "Kolkata, West Bengal (22.5726°N, 88.3639°E)",
            "Pune, Maharashtra (18.5204°N, 73.8567°E)",
            "Ahmedabad, Gujarat (23.0225°N, 72.5714°E)",
            "Jaipur, Rajasthan (26.9124°N, 75.7873°E)",
            "Surat, Gujarat (21.1702°N, 72.8311°E)"
        ])
        self.city_preset.currentIndexChanged.connect(self.on_city_preset_changed)
        location_layout.addWidget(self.city_preset, 0, 1)
        
        location_layout.addWidget(QLabel("Latitude:"), 1, 0)
        self.home_lat = QDoubleSpinBox()
        self.home_lat.setRange(-90, 90)
        self.home_lat.setValue(19.0760)
        self.home_lat.setDecimals(6)
        location_layout.addWidget(self.home_lat, 1, 1)
        
        location_layout.addWidget(QLabel("Longitude:"), 2, 0)
        self.home_lon = QDoubleSpinBox()
        self.home_lon.setRange(-180, 180)
        self.home_lon.setValue(72.8777)
        self.home_lon.setDecimals(6)
        location_layout.addWidget(self.home_lon, 2, 1)
        
        location_layout.addWidget(QLabel("Timezone:"), 3, 0)
        self.timezone = QLineEdit()
        self.timezone.setText("Asia/Kolkata")
        location_layout.addWidget(self.timezone, 3, 1)
        
        scroll_layout.addWidget(location_group)
        
        # Trip Details
        trip_group = QGroupBox("Trip Details")
        trip_layout = QGridLayout()
        trip_group.setLayout(trip_layout)
        
        trip_layout.addWidget(QLabel("From - Latitude:"), 0, 0)
        self.origin_lat = QDoubleSpinBox()
        self.origin_lat.setRange(-90, 90)
        self.origin_lat.setValue(19.0760)
        self.origin_lat.setDecimals(6)
        trip_layout.addWidget(self.origin_lat, 0, 1)
        
        trip_layout.addWidget(QLabel("From - Longitude:"), 1, 0)
        self.origin_lon = QDoubleSpinBox()
        self.origin_lon.setRange(-180, 180)
        self.origin_lon.setValue(72.8777)
        self.origin_lon.setDecimals(6)
        trip_layout.addWidget(self.origin_lon, 1, 1)
        
        trip_layout.addWidget(QLabel("To - Latitude:"), 2, 0)
        self.dest_lat = QDoubleSpinBox()
        self.dest_lat.setRange(-90, 90)
        self.dest_lat.setValue(18.5204)
        self.dest_lat.setDecimals(6)
        trip_layout.addWidget(self.dest_lat, 2, 1)
        
        trip_layout.addWidget(QLabel("To - Longitude:"), 3, 0)
        self.dest_lon = QDoubleSpinBox()
        self.dest_lon.setRange(-180, 180)
        self.dest_lon.setValue(73.8567)
        self.dest_lon.setDecimals(6)
        trip_layout.addWidget(self.dest_lon, 3, 1)
        
        trip_layout.addWidget(QLabel("Calculation Date:"), 4, 0)
        self.calc_date = QDateEdit()
        self.calc_date.setDate(QDate.currentDate())
        self.calc_date.setCalendarPopup(True)
        trip_layout.addWidget(self.calc_date, 4, 1)
        
        trip_layout.addWidget(QLabel("Departure Time:"), 5, 0)
        self.departure_datetime = QDateTimeEdit()
        current_dt = QDateTime.currentDateTime()
        self.departure_datetime.setDateTime(current_dt.addSecs(3600))
        self.departure_datetime.setCalendarPopup(True)
        trip_layout.addWidget(self.departure_datetime, 5, 1)
        
        trip_layout.addWidget(QLabel("Avg Speed (km/h):"), 6, 0)
        self.avg_speed = QDoubleSpinBox()
        self.avg_speed.setRange(10, 150)
        self.avg_speed.setValue(60)
        self.avg_speed.setSuffix(" km/h")
        trip_layout.addWidget(self.avg_speed, 6, 1)
        
        scroll_layout.addWidget(trip_group)
        
        scroll_layout.addStretch()
        
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        # Calculate button
        calc_button = QPushButton("🔋 Calculate Trip Plan")
        calc_button.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        calc_button.setMinimumHeight(45)
        calc_button.clicked.connect(self.calculate)
        layout.addWidget(calc_button)
        
        # Progress bar
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setTextVisible(True)
        layout.addWidget(self.progress)
        
        return panel
    
    def create_group(self, title, fields):
        """Helper to create a group box with fields"""
        group = QGroupBox(title)
        layout = QGridLayout()
        group.setLayout(layout)
        
        row = 0
        for field in fields:
            # Unpack tuple - handle optional decimals
            if len(field) == 7:
                label, field_type, attr_name, min_val, max_val, default, decimals = field
            else:
                label, field_type, attr_name, min_val, max_val, default = field
                decimals = 0
            
            layout.addWidget(QLabel(label + ":"), row, 0)
            
            if field_type == "spin":
                widget = QSpinBox()
                widget.setRange(int(min_val), int(max_val))
                widget.setValue(int(default))
            else:  # double
                widget = QDoubleSpinBox()
                widget.setRange(min_val, max_val)
                widget.setValue(default)
                widget.setDecimals(decimals if decimals > 0 else 0)
                
                if "Efficiency" in label or "Charge" in label or "kWh" in label:
                    widget.setSuffix(" %" if "%" in label else " kWh")
                elif "W" in label:
                    widget.setSuffix(" W")
                elif "°" in label:
                    widget.setSuffix("°")
            
            setattr(self, attr_name, widget)
            layout.addWidget(widget, row, 1)
            row += 1
        
        return group
    
    def create_results_panel(self):
        """Create right results panel"""
        panel = QWidget()
        layout = QVBoxLayout()
        panel.setLayout(layout)
        
        # Title
        title = QLabel("📊 Results")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        # Results display
        self.results_text = QTextEdit()
        self.results_text.setReadOnly(True)
        self.results_text.setFont(QFont("Consolas", 10))
        self.results_text.setPlaceholderText("Results will appear here after calculation...")
        layout.addWidget(self.results_text)
        
        # Initial message
        self.results_text.setPlainText("""
╔══════════════════════════════════════════════════════════════╗
║         Solar EV Charging Planner - Ready                    ║
╚══════════════════════════════════════════════════════════════╝

📋 Instructions:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. Fill in your solar panel system details (left panel)
2. Optionally configure battery storage
3. Select your EV model
4. Set your location (use city preset for quick selection)
5. Enter trip origin and destination coordinates
6. Click "Calculate Trip Plan" button

💡 Tips:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

• Use city presets for quick location setup
• For Indian cities, timezone is already set to "Asia/Kolkata"
• Calculation may take 10-20 seconds (fetching weather & route data)
• Results will show trip feasibility and energy breakdown

""")
        
        return panel
    
    def on_city_preset_changed(self, index):
        """Update coordinates when city preset is selected"""
        city_coords = {
            1: (19.0760, 72.8777),  # Mumbai
            2: (28.6139, 77.2090),  # Delhi
            3: (12.9716, 77.5946),  # Bangalore
            4: (17.3850, 78.4867),  # Hyderabad
            5: (13.0827, 80.2707),  # Chennai
            6: (22.5726, 88.3639),  # Kolkata
            7: (18.5204, 73.8567),  # Pune
            8: (23.0225, 72.5714),  # Ahmedabad
            9: (26.9124, 75.7873),  # Jaipur
            10: (21.1702, 72.8311),  # Surat
        }
        
        if index in city_coords:
            lat, lon = city_coords[index]
            self.home_lat.setValue(lat)
            self.home_lon.setValue(lon)
            self.origin_lat.setValue(lat)
            self.origin_lon.setValue(lon)
    
    def calculate(self):
        """Perform calculation"""
        try:
            # Build user configuration
            solar = SolarSystemInput(
                num_panels=self.num_panels.value(),
                panel_wattage=self.panel_wattage.value(),
                panel_efficiency=self.panel_efficiency.value() / 100.0,
                inverter_efficiency=self.inverter_efficiency.value() / 100.0,
                tilt_angle=self.tilt_angle.value(),
                azimuth=self.azimuth.value()
            )
            
            battery = BatterySystemInput(
                capacity_kwh=self.battery_capacity.value(),
                round_trip_efficiency=self.battery_efficiency.value() / 100.0,
                max_dod=0.90,
                current_soc=self.battery_soc.value() / 100.0
            ) if self.battery_capacity.value() > 0 else None
            
            ev = EVInput(
                ev_model=self.ev_model.currentText(),
                current_soc=self.ev_soc.value() / 100.0,
                charger_power_kw=self.charger_power.value()
            )
            
            home = LocationInput(
                latitude=self.home_lat.value(),
                longitude=self.home_lon.value(),
                timezone=self.timezone.text() or "Asia/Kolkata"
            )
            
            trip = TripInput(
                origin_latitude=self.origin_lat.value(),
                origin_longitude=self.origin_lon.value(),
                destination_latitude=self.dest_lat.value(),
                destination_longitude=self.dest_lon.value(),
                departure_datetime=self.departure_datetime.dateTime().toPyDateTime(),
                average_speed_kmh=self.avg_speed.value()
            )
            
            config = UserConfiguration(
                solar_system=solar,
                ev=ev,
                home_location=home,
                trip=trip,
                battery_system=battery,
                calculation_date=self.calc_date.date().toPyDate()
            )
            
            # Validate
            errors = config.validate()
            if errors:
                QMessageBox.warning(self, "Validation Error", 
                                  "Please fix the following errors:\n\n" + "\n".join(errors))
                return
            
            # Show progress
            self.progress.setVisible(True)
            self.progress.setRange(0, 0)  # Indeterminate
            self.progress.setFormat("Calculating... Please wait")
            self.statusBar().showMessage("Calculating route and weather data...")
            self.results_text.setPlainText("Calculating... Please wait...\n\nThis may take 10-20 seconds.")
            
            # Run in thread
            self.calc_thread = CalculationThread(config)
            self.calc_thread.finished.connect(self.on_calculation_finished)
            self.calc_thread.error.connect(self.on_calculation_error)
            self.calc_thread.start()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error starting calculation:\n{str(e)}")
            self.progress.setVisible(False)
    
    def on_calculation_finished(self, results: dict):
        """Handle calculation completion"""
        self.progress.setVisible(False)
        self.statusBar().showMessage("Calculation complete")
        
        if results['success']:
            self.display_results(results)
        else:
            error_msg = "\n".join(results.get('errors', ['Unknown error']))
            QMessageBox.warning(self, "Calculation Failed", 
                              f"Calculation failed:\n\n{error_msg}")
            self.results_text.setPlainText(f"❌ Calculation Failed\n\n{error_msg}")
    
    def on_calculation_error(self, error_msg: str):
        """Handle calculation error"""
        self.progress.setVisible(False)
        self.statusBar().showMessage("Error occurred")
        QMessageBox.critical(self, "Calculation Error", f"An error occurred:\n\n{error_msg}")
        self.results_text.setPlainText(f"❌ Error: {error_msg}")
    
    def display_results(self, results: dict):
        """Display results in results panel"""
        trip_info = results['trip_info']
        energy_req = results['energy_requirements']
        solar_gen = results['solar_generation']
        energy_bal = results['energy_balance']
        ev_specs = results['ev_specs']
        
        text = f"""
╔══════════════════════════════════════════════════════════════╗
║          SOLAR EV CHARGING PLANNER - RESULTS                 ║
╚══════════════════════════════════════════════════════════════╝

📍 TRIP INFORMATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Distance:            {trip_info['distance_km']:.2f} km
   Duration:            {trip_info.get('duration_hours', 0):.2f} hours
   Elevation Gain:      {trip_info.get('elevation_gain_m', 0) or 0:.1f} m
   Elevation Loss:      {trip_info.get('elevation_loss_m', 0) or 0:.1f} m

🔋 ENERGY REQUIREMENTS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Net Energy Needed:     {energy_req['net_energy_kwh']:.2f} kWh
   Base Energy:           {energy_req['base_energy_kwh']:.2f} kWh
   Speed Factor:          {energy_req['speed_factor']:.2f}x
   Terrain Factor:        {energy_req['terrain_factor']:.2f}x
   Temperature Factor:    {energy_req['temperature_factor']:.2f}x
   Regen Recovery:        {energy_req['regen_energy_kwh']:.2f} kWh

☀️ SOLAR GENERATION
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Total Daily Generation: {solar_gen['total_energy_kwh']:.2f} kWh
   Peak Power:             {solar_gen.get('peak_power_kw', 0) or 0:.2f} kW
   Average Power:          {solar_gen.get('average_power_kw', 0) or 0:.2f} kW
   Sunlight Hours:         {solar_gen.get('sunlight_hours', 0)}
   Peak Time:              {solar_gen.get('peak_time', 'N/A')}

⚡ ENERGY BALANCE
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Solar Used:              {energy_bal['total_solar_used_kwh']:.2f} kWh
   Battery Charged:         {energy_bal['total_battery_charged_kwh']:.2f} kWh
   Battery Discharged:      {energy_bal['total_battery_discharged_kwh']:.2f} kWh
   Grid Used:               {energy_bal['total_grid_used_kwh']:.2f} kWh
   EV Charged:              {energy_bal['total_ev_charged_kwh']:.2f} kWh
   Solar Self-Consumption:  {energy_bal['solar_self_consumption']*100:.1f}%

✅ FEASIBILITY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   {energy_bal['feasibility_message']}
   
   {'✅ Trip is feasible!' if energy_bal['trip_feasible'] else '⚠️ Trip may need more energy from grid'}

🚗 EV SPECIFICATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
   Model:              {ev_specs['model']}
   Battery Capacity:   {ev_specs['battery_capacity_kwh']:.1f} kWh
   Efficiency:         {ev_specs['efficiency_kwh_per_km']:.3f} kWh/km

"""
        
        self.results_text.setPlainText(text)


def main():
    """Main entry point for GUI application"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Modern look
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
