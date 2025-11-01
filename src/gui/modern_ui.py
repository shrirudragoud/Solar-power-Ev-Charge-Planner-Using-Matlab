"""
Modern PyQt6 UI for Solar EV Charging Planner
Multi-page interface with data persistence
"""

import sys
import json
import os
from pathlib import Path
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton,
                             QTextEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QTimeEdit, QGroupBox,
                             QStackedWidget, QListWidget, QListWidgetItem, QMessageBox,
                             QProgressBar, QDateTimeEdit, QScrollArea, QGridLayout,
                             QFrame, QSplitter, QProgressDialog)
from PyQt6.QtCore import Qt, QDate, QTime, QThread, pyqtSignal, QDateTime, QTimer
from PyQt6.QtGui import QFont, QColor, QPalette
from datetime import date, datetime

try:
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
except ImportError:
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

from src.main import SolarEVPlanner
from src.input.user_input import (
    UserConfiguration, SolarSystemInput, BatterySystemInput,
    EVInput, LocationInput, TripInput
)
from src.models.ev_models import list_ev_models
from src.services.geocoding_api import GeocodingService


# Data persistence file
DATA_FILE = "user_data.json"


class CalculationThread(QThread):
    """Thread for running calculations without blocking GUI"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)
    
    def __init__(self, user_config: UserConfiguration):
        super().__init__()
        self.user_config = user_config
        
    def run(self):
        try:
            self.progress.emit("Initializing planner...")
            planner = SolarEVPlanner()
            
            self.progress.emit("Calculating route...")
            results = planner.plan_trip(self.user_config)
            
            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e))


class ModernMainWindow(QMainWindow):
    """Modern main window with sidebar navigation"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Solar EV Charging Planner")
        self.setGeometry(100, 100, 1600, 1000)
        
        # Load saved data
        self.load_data()
        
        # Central widget with sidebar
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        central_widget.setLayout(main_layout)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Stacked widget for pages
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget, 1)
        
        # Create pages
        self.create_pages()
        
        # Status bar
        self.statusBar().showMessage("Ready")
        
        # Calculation thread
        self.calc_thread = None
        
        # Geocoding service and threads
        self.geocoder = GeocodingService()
        self.geocode_threads = []  # Store threads to prevent garbage collection
    
    def closeEvent(self, event):
        """Handle window close - cleanup threads"""
        # Wait for calculation thread
        if self.calc_thread and self.calc_thread.isRunning():
            self.calc_thread.terminate()
            self.calc_thread.wait(3000)  # Wait up to 3 seconds
        
        # Wait for geocoding threads
        for thread in self.geocode_threads:
            if thread.isRunning():
                thread.terminate()
                thread.wait(1000)
        
        event.accept()
        
    def create_sidebar(self):
        """Create sidebar navigation"""
        sidebar = QFrame()
        sidebar.setFrameShape(QFrame.Shape.StyledPanel)
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                min-width: 200px;
                max-width: 200px;
            }
        """)
        
        layout = QVBoxLayout()
        sidebar.setLayout(layout)
        
        # Title
        title = QLabel("⚡ Solar EV\nCharging Planner")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: white; padding: 20px;")
        layout.addWidget(title)
        
        # Navigation list
        self.nav_list = QListWidget()
        self.nav_list.setStyleSheet("""
            QListWidget {
                background-color: #2b2b2b;
                border: none;
                color: white;
                font-size: 12px;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #3b3b3b;
            }
            QListWidget::item:selected {
                background-color: #0078d4;
                color: white;
            }
            QListWidget::item:hover {
                background-color: #3b3b3b;
            }
        """)
        
        pages = [
            ("🏠 Home", "home"),
            ("☀️ Solar Panels", "solar"),
            ("🔋 Battery Storage", "battery"),
            ("🚗 Electric Vehicle", "ev"),
            ("📍 Location", "location"),
        ]
        
        for page_name, page_id in pages:
            item = QListWidgetItem(page_name)
            item.setData(Qt.ItemDataRole.UserRole, page_id)
            self.nav_list.addItem(item)
        
        self.nav_list.currentItemChanged.connect(self.on_page_changed)
        layout.addWidget(self.nav_list)
        
        layout.addStretch()
        
        # Version label
        version = QLabel("v1.0")
        version.setStyleSheet("color: #888; padding: 10px;")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)
        
        return sidebar
    
    def create_pages(self):
        """Create all pages"""
        self.pages = {}
        
        # Home page
        self.pages['home'] = self.create_home_page()
        self.stacked_widget.addWidget(self.pages['home'])
        
        # Solar page
        self.pages['solar'] = self.create_solar_page()
        self.stacked_widget.addWidget(self.pages['solar'])
        
        # Battery page
        self.pages['battery'] = self.create_battery_page()
        self.stacked_widget.addWidget(self.pages['battery'])
        
        # EV page
        self.pages['ev'] = self.create_ev_page()
        self.stacked_widget.addWidget(self.pages['ev'])
        
        # Location page
        self.pages['location'] = self.create_location_page()
        self.stacked_widget.addWidget(self.pages['location'])
        
        # Set home as default
        self.stacked_widget.setCurrentIndex(0)
        self.nav_list.setCurrentRow(0)
    
    def on_page_changed(self, current, previous):
        """Handle page navigation"""
        if current:
            page_id = current.data(Qt.ItemDataRole.UserRole)
            for i in range(self.stacked_widget.count()):
                if self.stacked_widget.widget(i) == self.pages[page_id]:
                    self.stacked_widget.setCurrentIndex(i)
                    break
    
    def create_home_page(self):
        """Create home/main calculation page"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        # Title
        title = QLabel("Trip Planning")
        title.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Input section
        input_group = QGroupBox("Trip Details")
        input_layout = QGridLayout()
        input_group.setLayout(input_layout)
        
        # From Location - City name input
        input_layout.addWidget(QLabel("From City:"), 0, 0)
        from_layout = QHBoxLayout()
        self.origin_city = QLineEdit()
        self.origin_city.setPlaceholderText("e.g., Mumbai, India")
        from_layout.addWidget(self.origin_city, 1)
        self.origin_lookup_btn = QPushButton("📍 Find")
        self.origin_lookup_btn.clicked.connect(lambda: self.lookup_location('origin'))
        from_layout.addWidget(self.origin_lookup_btn)
        input_layout.addLayout(from_layout, 0, 1, 1, 2)
        
        # From coordinates (hidden - auto-filled by geocoding, kept for internal use)
        from_coord_layout = QHBoxLayout()
        self.origin_lat = QDoubleSpinBox()
        self.origin_lat.setRange(-90, 90)
        self.origin_lat.setDecimals(6)
        self.origin_lat.setSuffix("° Lat")
        self.origin_lat.setVisible(False)  # Hide from user
        from_coord_layout.addWidget(self.origin_lat)
        self.origin_lon = QDoubleSpinBox()
        self.origin_lon.setRange(-180, 180)
        self.origin_lon.setDecimals(6)
        self.origin_lon.setSuffix("° Lon")
        self.origin_lon.setVisible(False)  # Hide from user
        from_coord_layout.addWidget(self.origin_lon)
        from_coords_widget = QWidget()
        from_coords_widget.setLayout(from_coord_layout)
        from_coords_widget.setVisible(False)  # Hide entire widget
        input_layout.addWidget(from_coords_widget, 1, 0, 1, 3)
        
        # To Location - City name input
        input_layout.addWidget(QLabel("To City:"), 2, 0)
        to_layout = QHBoxLayout()
        self.dest_city = QLineEdit()
        self.dest_city.setPlaceholderText("e.g., Delhi, India")
        to_layout.addWidget(self.dest_city, 1)
        self.dest_lookup_btn = QPushButton("📍 Find")
        self.dest_lookup_btn.clicked.connect(lambda: self.lookup_location('dest'))
        to_layout.addWidget(self.dest_lookup_btn)
        input_layout.addLayout(to_layout, 2, 1, 1, 2)
        
        # To coordinates (hidden - auto-filled by geocoding, kept for internal use)
        to_coord_layout = QHBoxLayout()
        self.dest_lat = QDoubleSpinBox()
        self.dest_lat.setRange(-90, 90)
        self.dest_lat.setDecimals(6)
        self.dest_lat.setSuffix("° Lat")
        self.dest_lat.setVisible(False)  # Hide from user
        to_coord_layout.addWidget(self.dest_lat)
        self.dest_lon = QDoubleSpinBox()
        self.dest_lon.setRange(-180, 180)
        self.dest_lon.setDecimals(6)
        self.dest_lon.setSuffix("° Lon")
        self.dest_lon.setVisible(False)  # Hide from user
        to_coord_layout.addWidget(self.dest_lon)
        to_coords_widget = QWidget()
        to_coords_widget.setLayout(to_coord_layout)
        to_coords_widget.setVisible(False)  # Hide entire widget
        input_layout.addWidget(to_coords_widget, 3, 0, 1, 3)
        
        input_layout.addWidget(QLabel("Departure Date & Time:"), 4, 0)
        # Date and time picker - ensure time can be selected
        datetime_layout = QHBoxLayout()
        # Date picker
        self.trip_date = QDateEdit()
        self.trip_date.setCalendarPopup(True)
        self.trip_date.setDate(QDate.currentDate().addDays(1))
        self.trip_date.setDisplayFormat("yyyy-MM-dd")
        datetime_layout.addWidget(self.trip_date)
        datetime_layout.addWidget(QLabel("Time:"))
        # Time picker
        self.trip_time = QTimeEdit()
        current_time = QDateTime.currentDateTime().time()
        self.trip_time.setTime(current_time.addSecs(3600))  # 1 hour from now
        self.trip_time.setDisplayFormat("HH:mm")
        datetime_layout.addWidget(self.trip_time)
        datetime_widget = QWidget()
        datetime_widget.setLayout(datetime_layout)
        input_layout.addWidget(datetime_widget, 4, 1)
        
        # Helper label to explain
        info_label = QLabel("⚠️ This sets both the calculation date and departure time")
        info_label.setStyleSheet("color: #666; font-size: 10pt;")
        input_layout.addWidget(info_label, 5, 0, 1, 2)
        
        input_layout.addWidget(QLabel("Speed (km/h):"), 6, 0)
        self.avg_speed = QDoubleSpinBox()
        self.avg_speed.setRange(10, 150)
        self.avg_speed.setValue(60)
        input_layout.addWidget(self.avg_speed, 6, 1)
        
        # Load saved values
        self.load_trip_data()
        
        layout.addWidget(input_group)
        
        # Calculate button
        calc_btn = QPushButton("🚀 Calculate Trip")
        calc_btn.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        calc_btn.setMinimumHeight(50)
        calc_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078d4;
                color: white;
                border-radius: 5px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #106ebe;
            }
            QPushButton:pressed {
                background-color: #005a9e;
            }
        """)
        calc_btn.clicked.connect(self.calculate_trip)
        layout.addWidget(calc_btn)
        
        # Results area - Main focus on energy comparison
        results_splitter = QSplitter(Qt.Orientation.Vertical)
        
        # Top: Key metrics and pie chart
        top_widget = QWidget()
        top_layout = QHBoxLayout()
        top_widget.setLayout(top_layout)
        
        # Left: Key metrics
        metrics_widget = QGroupBox("Energy Summary")
        metrics_layout = QVBoxLayout()
        metrics_widget.setLayout(metrics_layout)
        
        self.energy_needed_label = QLabel("Energy Needed: -- kWh")
        self.energy_needed_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        metrics_layout.addWidget(self.energy_needed_label)
        
        self.solar_used_label = QLabel("Solar Available: -- kWh")
        self.solar_used_label.setStyleSheet("color: green; font-size: 11px;")
        metrics_layout.addWidget(self.solar_used_label)
        
        self.grid_used_label = QLabel("Grid Needed: -- kWh")
        self.grid_used_label.setStyleSheet("color: red; font-size: 11px;")
        metrics_layout.addWidget(self.grid_used_label)
        
        self.solar_percent_label = QLabel("Solar: --%")
        self.solar_percent_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.solar_percent_label.setStyleSheet("color: green;")
        metrics_layout.addWidget(self.solar_percent_label)
        
        # Remove feasibility label from summary - keep it only in detailed results
        
        metrics_layout.addStretch()
        top_layout.addWidget(metrics_widget)
        
        # Right: Pie chart for energy source
        pie_widget = QGroupBox("Energy Sources")
        pie_layout = QVBoxLayout()
        pie_widget.setLayout(pie_layout)
        pie_layout.setContentsMargins(5, 5, 5, 5)
        
        # Pie chart - proper size matching text area
        self.pie_fig = Figure(figsize=(5, 4.5))  # Better proportions
        self.pie_canvas = FigureCanvas(self.pie_fig)
        pie_layout.addWidget(self.pie_canvas)
        
        top_layout.addWidget(pie_widget)
        top_layout.setStretch(0, 1)  # Energy summary: 1 part
        top_layout.setStretch(1, 2)  # Pie chart: 2 parts
        
        results_splitter.addWidget(top_widget)
        
        # Middle: Graphs - Side by side (horizontal layout)
        graph_widget = QWidget()
        graph_layout = QVBoxLayout()
        graph_layout.setContentsMargins(5, 5, 5, 5)
        graph_widget.setLayout(graph_layout)
        
        graph_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Weather graph - proper size for side-by-side
        self.weather_fig = Figure(figsize=(6, 4.5))  # Better proportions
        self.weather_canvas = FigureCanvas(self.weather_fig)
        graph_splitter.addWidget(self.weather_canvas)
        
        # Energy flow graph - proper size for side-by-side
        self.energy_fig = Figure(figsize=(6, 4.5))  # Better proportions
        self.energy_canvas = FigureCanvas(self.energy_fig)
        graph_splitter.addWidget(self.energy_canvas)
        
        graph_layout.addWidget(graph_splitter)
        results_splitter.addWidget(graph_widget)
        
        # Bottom: Detailed results - Horizontal layout (no scrolling)
        details_widget = QWidget()
        details_layout = QHBoxLayout()  # Changed to horizontal
        details_layout.setContentsMargins(5, 5, 5, 5)
        details_layout.setSpacing(10)
        details_widget.setLayout(details_layout)
        
        # Create detail sections container
        self.details_container = QWidget()
        self.details_layout = QHBoxLayout()  # Horizontal layout
        self.details_layout.setContentsMargins(5, 5, 5, 5)
        self.details_layout.setSpacing(10)
        self.details_container.setLayout(self.details_layout)
        
        details_layout.addWidget(self.details_container)
        results_splitter.addWidget(details_widget)
        
        results_splitter.setSizes([300, 450, 200])  # More space for graphs, less for details
        layout.addWidget(results_splitter, 1)
        
        return page
    
    def _create_detail_section(self, title: str, data: dict):
        """Create a formatted detail section - horizontal layout"""
        group = QGroupBox(title)
        group.setFixedWidth(240)  # Fixed width for consistent horizontal layout
        group.setFont(QFont("Arial", 9, QFont.Weight.Bold))
        grid = QVBoxLayout()  # Vertical layout within each section
        grid.setContentsMargins(8, 10, 8, 8)
        grid.setSpacing(4)
        group.setLayout(grid)
        
        for key, value in data.items():
            item_layout = QHBoxLayout()
            item_layout.setContentsMargins(0, 0, 0, 0)
            label = QLabel(f"{key}:")
            label.setFont(QFont("Arial", 7))
            label.setStyleSheet("font-weight: bold; color: #555;")
            label.setMinimumWidth(105)  # Fixed width for alignment
            value_label = QLabel(str(value))
            value_label.setFont(QFont("Arial", 7))
            value_label.setStyleSheet("color: #333;")
            value_label.setWordWrap(True)
            
            item_layout.addWidget(label)
            item_layout.addWidget(value_label)
            item_layout.addStretch()
            
            item_widget = QWidget()
            item_widget.setLayout(item_layout)
            grid.addWidget(item_widget)
        
        grid.addStretch()
        self.details_layout.addWidget(group)
    
    def create_solar_page(self):
        """Create solar panel configuration page"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        title = QLabel("☀️ Solar Panel Configuration")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(title)
        
        group = QGroupBox("Solar System Details")
        grid = QGridLayout()
        group.setLayout(grid)
        
        fields = [
            ("Number of Panels", "num_panels", 1, 1000, 10),
            ("Panel Wattage (W)", "panel_wattage", 50, 5000, 400, 0),
            ("Panel Efficiency (%)", "panel_efficiency", 10, 30, 18, 1),
            ("Inverter Efficiency (%)", "inverter_efficiency", 80, 100, 96, 1),
            ("Tilt Angle (°)", "tilt_angle", 0, 90, 30, 1),
            ("Azimuth/Direction (°)", "azimuth", 0, 360, 180, 1),
        ]
        
        row = 0
        for field in fields:
            if len(field) == 6:
                label, attr, min_v, max_v, default, decimals = field
            else:
                label, attr, min_v, max_v, default = field
                decimals = 0
            
            grid.addWidget(QLabel(label + ":"), row, 0)
            widget = QDoubleSpinBox() if decimals > 0 or "Wattage" in label else QSpinBox()
            if isinstance(widget, QDoubleSpinBox):
                widget.setRange(min_v, max_v)
                widget.setValue(default)
                widget.setDecimals(decimals)
            else:
                widget.setRange(int(min_v), int(max_v))
                widget.setValue(int(default))
            setattr(self, attr, widget)
            grid.addWidget(widget, row, 1)
            row += 1
        
        layout.addWidget(group)
        
        # Load saved values
        self.load_solar_data()
        
        # Save button
        save_btn = QPushButton("💾 Save Solar Configuration")
        save_btn.clicked.connect(self.save_solar_data)
        layout.addWidget(save_btn)
        layout.addStretch()
        
        return page
    
    def create_battery_page(self):
        """Create battery storage configuration page"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        title = QLabel("🔋 Battery Storage Configuration")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(title)
        
        group = QGroupBox("Battery System Details")
        grid = QGridLayout()
        group.setLayout(grid)
        
        fields = [
            ("Battery Capacity (kWh)", "battery_capacity", 0, 1000, 13.5, 1),
            ("Round-Trip Efficiency (%)", "battery_efficiency", 50, 100, 90, 1),
            ("Current Charge (%)", "battery_soc", 0, 100, 50, 1),
        ]
        
        row = 0
        for label, attr, min_v, max_v, default, decimals in fields:
            grid.addWidget(QLabel(label + ":"), row, 0)
            widget = QDoubleSpinBox()
            widget.setRange(min_v, max_v)
            widget.setValue(default)
            widget.setDecimals(decimals)
            setattr(self, attr, widget)
            grid.addWidget(widget, row, 1)
            row += 1
        
        layout.addWidget(group)
        
        # Load saved values
        self.load_battery_data()
        
        # Save button
        save_btn = QPushButton("💾 Save Battery Configuration")
        save_btn.clicked.connect(self.save_battery_data)
        layout.addWidget(save_btn)
        layout.addStretch()
        
        return page
    
    def create_ev_page(self):
        """Create EV selection page"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        title = QLabel("🚗 Electric Vehicle Selection")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(title)
        
        group = QGroupBox("Vehicle Details")
        grid = QGridLayout()
        group.setLayout(grid)
        
        grid.addWidget(QLabel("EV Model:"), 0, 0)
        self.ev_model = QComboBox()
        self.ev_model.addItems(list_ev_models())
        self.ev_model.setCurrentText("Tesla Model 3 Standard")
        grid.addWidget(self.ev_model, 0, 1)
        
        grid.addWidget(QLabel("Current Charge (%):"), 1, 0)
        self.ev_soc = QDoubleSpinBox()
        self.ev_soc.setRange(0, 100)
        self.ev_soc.setValue(80)
        self.ev_soc.setDecimals(1)
        grid.addWidget(self.ev_soc, 1, 1)
        
        grid.addWidget(QLabel("Charger Power (kW):"), 2, 0)
        self.charger_power = QDoubleSpinBox()
        self.charger_power.setRange(1, 50)
        self.charger_power.setValue(7.2)
        self.charger_power.setDecimals(1)
        grid.addWidget(self.charger_power, 2, 1)
        
        layout.addWidget(group)
        
        # Load saved values
        self.load_ev_data()
        
        # Save button
        save_btn = QPushButton("💾 Save EV Configuration")
        save_btn.clicked.connect(self.save_ev_data)
        layout.addWidget(save_btn)
        layout.addStretch()
        
        return page
    
    def create_location_page(self):
        """Create location configuration page"""
        page = QWidget()
        layout = QVBoxLayout()
        page.setLayout(layout)
        
        title = QLabel("📍 Location Configuration")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        layout.addWidget(title)
        
        group = QGroupBox("Home Location")
        grid = QGridLayout()
        group.setLayout(grid)
        
        grid.addWidget(QLabel("Select City:"), 0, 0)
        self.city_preset = QComboBox()
        self.city_preset.addItems([
            "Custom",
            "Mumbai, Maharashtra",
            "Delhi",
            "Bangalore, Karnataka",
            "Hyderabad, Telangana",
            "Chennai, Tamil Nadu",
            "Kolkata, West Bengal",
            "Pune, Maharashtra",
            "Ahmedabad, Gujarat",
            "Jaipur, Rajasthan",
            "Surat, Gujarat"
        ])
        self.city_preset.currentIndexChanged.connect(self.on_city_changed)
        grid.addWidget(self.city_preset, 0, 1)
        
        grid.addWidget(QLabel("Latitude:"), 1, 0)
        self.home_lat = QDoubleSpinBox()
        self.home_lat.setRange(-90, 90)
        self.home_lat.setValue(19.0760)
        self.home_lat.setDecimals(6)
        grid.addWidget(self.home_lat, 1, 1)
        
        grid.addWidget(QLabel("Longitude:"), 2, 0)
        self.home_lon = QDoubleSpinBox()
        self.home_lon.setRange(-180, 180)
        self.home_lon.setValue(72.8777)
        self.home_lon.setDecimals(6)
        grid.addWidget(self.home_lon, 2, 1)
        
        grid.addWidget(QLabel("Timezone:"), 3, 0)
        self.timezone = QLineEdit()
        self.timezone.setText("Asia/Kolkata")
        grid.addWidget(self.timezone, 3, 1)
        
        layout.addWidget(group)
        
        # Load saved values
        self.load_location_data()
        
        # Save button
        save_btn = QPushButton("💾 Save Location")
        save_btn.clicked.connect(self.save_location_data)
        layout.addWidget(save_btn)
        layout.addStretch()
        
        return page
    
    def on_city_changed(self, index):
        """Handle city preset selection"""
        cities = {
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
        if index in cities:
            lat, lon = cities[index]
            self.home_lat.setValue(lat)
            self.home_lon.setValue(lon)
    
    # Data persistence methods
    def load_data(self):
        """Load saved data from file"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, 'r') as f:
                    self.saved_data = json.load(f)
            except:
                self.saved_data = {}
        else:
            self.saved_data = {}
    
    def save_data(self):
        """Save all data to file"""
        with open(DATA_FILE, 'w') as f:
            json.dump(self.saved_data, f, indent=2)
    
    def load_solar_data(self):
        """Load solar data"""
        if 'solar' in self.saved_data:
            data = self.saved_data['solar']
            self.num_panels.setValue(data.get('num_panels', 10))
            self.panel_wattage.setValue(data.get('panel_wattage', 400))
            self.panel_efficiency.setValue(data.get('panel_efficiency', 18))
            self.inverter_efficiency.setValue(data.get('inverter_efficiency', 96))
            self.tilt_angle.setValue(data.get('tilt_angle', 30))
            self.azimuth.setValue(data.get('azimuth', 180))
    
    def save_solar_data(self):
        """Save solar data"""
        self.saved_data['solar'] = {
            'num_panels': self.num_panels.value(),
            'panel_wattage': self.panel_wattage.value(),
            'panel_efficiency': self.panel_efficiency.value(),
            'inverter_efficiency': self.inverter_efficiency.value(),
            'tilt_angle': self.tilt_angle.value(),
            'azimuth': self.azimuth.value(),
        }
        self.save_data()
        QMessageBox.information(self, "Saved", "Solar panel configuration saved!")
    
    def load_battery_data(self):
        """Load battery data"""
        if 'battery' in self.saved_data:
            data = self.saved_data['battery']
            self.battery_capacity.setValue(data.get('capacity', 13.5))
            self.battery_efficiency.setValue(data.get('efficiency', 90))
            self.battery_soc.setValue(data.get('soc', 50))
    
    def save_battery_data(self):
        """Save battery data"""
        self.saved_data['battery'] = {
            'capacity': self.battery_capacity.value(),
            'efficiency': self.battery_efficiency.value(),
            'soc': self.battery_soc.value(),
        }
        self.save_data()
        QMessageBox.information(self, "Saved", "Battery configuration saved!")
    
    def load_ev_data(self):
        """Load EV data"""
        if 'ev' in self.saved_data:
            data = self.saved_data['ev']
            model = data.get('model', 'Tesla Model 3 Standard')
            if model in list_ev_models():
                self.ev_model.setCurrentText(model)
            self.ev_soc.setValue(data.get('soc', 80))
            self.charger_power.setValue(data.get('charger_power', 7.2))
    
    def save_ev_data(self):
        """Save EV data"""
        self.saved_data['ev'] = {
            'model': self.ev_model.currentText(),
            'soc': self.ev_soc.value(),
            'charger_power': self.charger_power.value(),
        }
        self.save_data()
        QMessageBox.information(self, "Saved", "EV configuration saved!")
    
    def load_location_data(self):
        """Load location data"""
        if 'location' in self.saved_data:
            data = self.saved_data['location']
            self.home_lat.setValue(data.get('lat', 19.0760))
            self.home_lon.setValue(data.get('lon', 72.8777))
            self.timezone.setText(data.get('timezone', 'Asia/Kolkata'))
    
    def save_location_data(self):
        """Save location data"""
        self.saved_data['location'] = {
            'lat': self.home_lat.value(),
            'lon': self.home_lon.value(),
            'timezone': self.timezone.text(),
        }
        self.save_data()
        QMessageBox.information(self, "Saved", "Location saved!")
    
    def load_trip_data(self):
        """Load trip data"""
        if 'trip' in self.saved_data:
            data = self.saved_data['trip']
            self.origin_lat.setValue(data.get('origin_lat', 19.0760))
            self.origin_lon.setValue(data.get('origin_lon', 72.8777))
            self.dest_lat.setValue(data.get('dest_lat', 28.6139))
            self.dest_lon.setValue(data.get('dest_lon', 77.2090))
            # Load combined datetime if saved
            # Load date and time pickers
            if 'trip_date' in data:
                date_str = data['trip_date']
                qdate = QDate.fromString(date_str, Qt.DateFormat.ISODate)
                if qdate.isValid():
                    self.trip_date.setDate(qdate)
            if 'trip_time' in data:
                time_str = data['trip_time']
                qtime = QTime.fromString(time_str, "HH:mm")
                if qtime.isValid():
                    self.trip_time.setTime(qtime)
            # Backward compatibility: load old trip_datetime if exists
            elif 'trip_datetime' in data:
                from PyQt6.QtCore import QDateTime
                datetime_str = data['trip_datetime']
                qdatetime = QDateTime.fromString(datetime_str, Qt.DateFormat.ISODate)
                if qdatetime.isValid():
                    self.trip_date.setDate(qdatetime.date())
                    self.trip_time.setTime(qdatetime.time())
            self.avg_speed.setValue(data.get('speed', 60))
    
    def lookup_location(self, location_type: str):
        """Look up coordinates from city name"""
        if location_type == 'origin':
            city_input = self.origin_city.text().strip()
            lat_widget = self.origin_lat
            lon_widget = self.origin_lon
        else:  # dest
            city_input = self.dest_city.text().strip()
            lat_widget = self.dest_lat
            lon_widget = self.dest_lon
        
        if not city_input:
            QMessageBox.warning(self, "No Input", "Please enter a city name")
            return
        
        # Show loading
        btn = self.origin_lookup_btn if location_type == 'origin' else self.dest_lookup_btn
        btn.setText("🔍 Searching...")
        btn.setEnabled(False)
        self.statusBar().showMessage(f"Looking up {city_input}...")
        
        # Geocode in background thread
        class GeocodeThread(QThread):
            finished = pyqtSignal(object, str)  # result, location_type
            
            def __init__(self, geocoder, city_name, loc_type):
                super().__init__()
                self.geocoder = geocoder
                self.city_name = city_name
                self.loc_type = loc_type
            
            def run(self):
                result = self.geocoder.geocode(self.city_name)
                self.finished.emit(result, self.loc_type)
        
        # Clean up old threads
        self.geocode_threads = [t for t in self.geocode_threads if t.isRunning()]
        
        geocode_thread = GeocodeThread(self.geocoder, city_input, location_type)
        geocode_thread.finished.connect(lambda result, loc_type: self.on_geocode_finished(
            result, loc_type, lat_widget, lon_widget, btn, geocode_thread
        ))
        self.geocode_threads.append(geocode_thread)
        geocode_thread.start()
    
    def on_geocode_finished(self, result, location_type, lat_widget, lon_widget, btn, thread):
        """Handle geocoding completion"""
        btn.setText("📍 Find")
        btn.setEnabled(True)
        
        # Remove thread from list
        if thread in self.geocode_threads:
            self.geocode_threads.remove(thread)
        
        if result:
            lat, lon, display_name = result
            # Update UI
            lat_widget.setValue(lat)
            lon_widget.setValue(lon)
            # Update city field with full name
            if location_type == 'origin':
                self.origin_city.setText(display_name)
            else:
                self.dest_city.setText(display_name)
            self.statusBar().showMessage(f"Found: {display_name}")
            QMessageBox.information(self, "Location Found", 
                                  f"Found coordinates for:\n{display_name}\n\nLat: {lat:.6f}\nLon: {lon:.6f}")
        else:
            city_input = self.origin_city.text() if location_type == 'origin' else self.dest_city.text()
            self.statusBar().showMessage("Location not found")
            QMessageBox.warning(self, "Not Found", 
                              f"Could not find coordinates for: {city_input}\n\nPlease try:\n- More specific name (e.g., 'Mumbai, India')\n- Or enter coordinates manually")
    
    def calculate_trip(self):
        """Calculate trip plan"""
        # Build configuration
        try:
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
            
            # Get departure datetime (combined date and time picker)
            # Combine date and time pickers
            trip_date_py = self.trip_date.date().toPyDate()
            trip_time_py = self.trip_time.time().toPyTime()
            departure_dt = datetime.combine(trip_date_py, trip_time_py)
            calculation_dt = trip_date_py
            
            trip = TripInput(
                origin_latitude=self.origin_lat.value(),
                origin_longitude=self.origin_lon.value(),
                destination_latitude=self.dest_lat.value(),
                destination_longitude=self.dest_lon.value(),
                departure_datetime=departure_dt,  # Full datetime with date and time
                average_speed_kmh=self.avg_speed.value()
            )
            
            config = UserConfiguration(
                solar_system=solar,
                ev=ev,
                home_location=home,
                trip=trip,
                battery_system=battery,
                calculation_date=calculation_dt  # Extract date from datetime picker
            )
            
            # Validate
            errors = config.validate()
            if errors:
                QMessageBox.warning(self, "Validation Error", "\n".join(errors))
                return
            
            # Show progress dialog
            self.progress_dialog = QProgressDialog("Calculating...", "Cancel", 0, 0, self)
            self.progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
            self.progress_dialog.show()
            
            # Run calculation
            self.calc_thread = CalculationThread(config)
            self.calc_thread.finished.connect(self.on_calculation_finished)
            self.calc_thread.error.connect(self.on_calculation_error)
            self.calc_thread.progress.connect(self.on_progress_update)
            self.calc_thread.start()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error: {str(e)}")
    
    def on_progress_update(self, message):
        """Update progress message"""
        if hasattr(self, 'progress_dialog'):
            self.progress_dialog.setLabelText(message)
    
    def on_calculation_finished(self, results: dict):
        """Handle calculation completion"""
        if hasattr(self, 'progress_dialog'):
            self.progress_dialog.close()
        
        if results['success']:
            self.display_results(results)
        else:
            QMessageBox.warning(self, "Error", "\n".join(results.get('errors', [])))
    
    def on_calculation_error(self, error_msg: str):
        """Handle calculation error"""
        if hasattr(self, 'progress_dialog'):
            self.progress_dialog.close()
        QMessageBox.critical(self, "Error", error_msg)
    
    def display_results(self, results: dict):
        """Display results with graphs and key metrics"""
        trip_info = results['trip_info']
        energy_req = results['energy_requirements']
        solar_gen = results['solar_generation']
        energy_bal = results['energy_balance']
        ev_specs = results['ev_specs']
        charging_window = results.get('charging_window', {})
        
        # Key metrics - Main focus
        energy_needed = energy_req['net_energy_kwh']
        
        # Charging window analysis - use these values for display and percentages
        available_hours = charging_window.get('available_hours', 0)
        solar_in_window = charging_window.get('solar_available_in_window_kwh', 0)
        grid_needed = charging_window.get('grid_needed_kwh', 0)
        solar_sufficient = charging_window.get('solar_sufficient', False)
        
        # Calculate percentages based on ACTUAL energy sources used (solar available vs grid needed)
        # Total energy = solar available + grid needed (for what we actually need)
        # Note: solar_in_window is what we can use, grid_needed is what we still need
        total_source_energy = solar_in_window + grid_needed if grid_needed > 0 else solar_in_window
        if total_source_energy > 0:
            solar_percent = (solar_in_window / total_source_energy * 100) if solar_in_window > 0 else 0
            grid_percent = (grid_needed / total_source_energy * 100) if grid_needed > 0 else 0
        else:
            solar_percent = 0
            grid_percent = 0
        
        self.energy_needed_label.setText(f"Energy Needed: {energy_needed:.2f} kWh")
        
        # Show charging window info
        if available_hours > 0:
            window_info = f"\nTime Available: {available_hours:.1f} hours"
            self.energy_needed_label.setText(self.energy_needed_label.text() + window_info)
        
        self.solar_used_label.setText(f"Solar Available: {solar_in_window:.2f} kWh")
        self.grid_used_label.setText(f"Grid Needed: {grid_needed:.2f} kWh")
        
        if solar_sufficient:
            self.solar_percent_label.setText(f"Solar Sufficient: 100%")
            self.solar_percent_label.setStyleSheet("color: green;")
        else:
            self.solar_percent_label.setText(f"Solar: {solar_percent:.1f}% | Grid: {grid_percent:.1f}%")
            self.solar_percent_label.setStyleSheet("color: orange;")
        
        # Feasibility label removed from summary - shown in detailed results only
        
        # Charging window details
        efficiency = charging_window.get('efficiency_breakdown', {})
        overall_eff = efficiency.get('overall_efficiency', 0)
        
        # Clear previous details
        for i in reversed(range(self.details_layout.count())):
            self.details_layout.itemAt(i).widget().setParent(None)
        
        # Create structured detail sections
        self._create_detail_section("Trip Information", {
            "Distance": f"{trip_info['distance_km']:.2f} km",
            "Duration": f"{trip_info.get('duration_hours', 0):.2f} hours",
            "Elevation Gain": f"{trip_info.get('elevation_gain_m', 0) or 0:.1f} m",
            "Elevation Loss": f"{trip_info.get('elevation_loss_m', 0) or 0:.1f} m"
        })
        
        self._create_detail_section("Charging Window Analysis", {
            "Time Available": f"{available_hours:.1f} hours",
            "Solar Available": f"{solar_in_window:.2f} kWh",
            "Battery Available": f"{charging_window.get('battery_energy_available_kwh', 0):.2f} kWh",
            "Total Available": f"{charging_window.get('total_energy_available_kwh', 0):.2f} kWh",
            "Grid Needed": f"{grid_needed:.2f} kWh",
            "Solar Sufficient": "Yes" if solar_sufficient else "No"
        })
        
        self._create_detail_section("Energy Requirements", {
            "Net Energy Needed": f"{energy_req['net_energy_kwh']:.2f} kWh",
            "Base Energy": f"{energy_req['base_energy_kwh']:.2f} kWh",
            "Speed Factor": f"{energy_req['speed_factor']:.2f}x",
            "Terrain Factor": f"{energy_req['terrain_factor']:.2f}x",
            "Temperature Factor": f"{energy_req['temperature_factor']:.2f}x",
            "Regen Recovery": f"{energy_req['regen_energy_kwh']:.2f} kWh"
        })
        
        self._create_detail_section("Solar Generation", {
            "Total Daily Generation": f"{solar_gen['total_energy_kwh']:.2f} kWh",
            "Solar in Charging Window": f"{solar_in_window:.2f} kWh",
            "Peak Power": f"{solar_gen.get('peak_power_kw', 0) or 0:.2f} kW",
            "Average Power": f"{solar_gen.get('average_power_kw', 0) or 0:.2f} kW",
            "Sunlight Hours": f"{solar_gen.get('sunlight_hours', 0)}",
            "Peak Time": f"{solar_gen.get('peak_time', 'N/A')}"
        })
        
        # Energy Flow & Efficiency - use actual values from energy_balance
        # Calculate solar used from hourly data if total shows 0
        solar_used_display = energy_bal.get('total_solar_used_kwh', 0)
        battery_charged_display = energy_bal.get('total_battery_charged_kwh', 0)
        
        # If values are 0, try to get from hourly_data summary
        if solar_used_display == 0 and 'hourly_data' in results and results['hourly_data']:
            import pandas as pd
            try:
                hourly_df = pd.DataFrame(results['hourly_data'])
                if 'solar_to_ev_kwh' in hourly_df.columns:
                    solar_used_display = hourly_df['solar_to_ev_kwh'].sum()
                if 'solar_to_battery_kwh' in hourly_df.columns:
                    battery_charged_display = hourly_df['solar_to_battery_kwh'].sum() if battery_charged_display == 0 else battery_charged_display
            except:
                pass
        
        self._create_detail_section("Energy Flow & Efficiency", {
            "Solar Used": f"{solar_used_display:.2f} kWh",
            "Battery Charged": f"{battery_charged_display:.2f} kWh",
            "Battery Discharged": f"{energy_bal.get('total_battery_discharged_kwh', 0):.2f} kWh",
            "Grid Used": f"{energy_bal.get('total_grid_used_kwh', 0):.2f} kWh",
            "EV Charged": f"{energy_bal.get('total_ev_charged_kwh', 0):.2f} kWh",
            "Solar Self-Consumption": f"{(energy_bal.get('solar_self_consumption', 0)*100):.1f}%",
            "Overall Efficiency": f"{overall_eff:.1f}%",
            "Energy Loss": f"{efficiency.get('total_loss_kwh', 0):.2f} kWh ({efficiency.get('loss_percentage', 0):.1f}%)"
        })
        
        # Add EV info as a section in horizontal layout
        self._create_detail_section("EV Specifications", {
            "Model": ev_specs['model'],
            "Battery Capacity": f"{ev_specs['battery_capacity_kwh']:.1f} kWh",
            "Efficiency": f"{ev_specs['efficiency_kwh_per_km']:.3f} kWh/km"
        })
        
        # Create graphs with pie chart - pass charging window values and trip info
        self.create_graphs(results, solar_in_window, grid_needed, available_hours)
    
    def create_graphs(self, results: dict, solar_available: float = 0, grid_needed: float = 0, available_hours: float = 0):
        """Create weather, energy graphs, and pie chart"""
        # Clear previous graphs
        self.weather_fig.clear()
        self.energy_fig.clear()
        self.pie_fig.clear()
        
        # Pie chart for energy sources - use charging window values (actual available vs needed)
        pie_ax = self.pie_fig.add_subplot(111)
        if solar_available > 0 or grid_needed > 0:
            labels = ['Solar Power', 'Grid Power']
            sizes = [solar_available, grid_needed]
            colors = ['#2ecc71', '#e74c3c']  # Green for solar, red for grid
            explode = (0.05, 0.05)  # Slight separation
            
            # Make chart bigger, text smaller
            pie_ax.pie(sizes, explode=explode, labels=labels, colors=colors,
                      autopct='%1.1f%%', shadow=True, startangle=90,
                      textprops={'fontsize': 9, 'fontweight': 'normal'},  # Smaller font
                      labeldistance=1.05,  # Labels further from pie
                      pctdistance=0.85)  # Percentages closer to center
            pie_ax.set_title('Energy Sources (kWh)', fontsize=10, fontweight='bold', pad=8)
        else:
            pie_ax.text(0.5, 0.5, 'No data', ha='center', va='center', fontsize=12)
            pie_ax.set_title('Energy Sources', fontsize=11)
        
        self.pie_fig.tight_layout(pad=2.0)  # Less padding for more chart space
        
        # Get hourly data if available
        hourly_data = results.get('hourly_data')
        if hourly_data and isinstance(hourly_data, list) and len(hourly_data) > 0:
            # Convert to DataFrame if needed
            import pandas as pd
            df = pd.DataFrame(hourly_data)
            
            # Debug: Check what columns we have and their data
            print(f"\n=== Energy Flow Graph Debug ===")
            print(f"DataFrame columns: {df.columns.tolist()}")
            print(f"DataFrame shape: {df.shape}")
            if 'ev_charging_kwh' in df.columns:
                ev_sum = df['ev_charging_kwh'].sum()
                ev_max = df['ev_charging_kwh'].max()
                ev_nonzero = (df['ev_charging_kwh'] > 0).sum()
                print(f"EV Charging - sum: {ev_sum:.2f}, max: {ev_max:.2f}, non-zero hours: {ev_nonzero}/{len(df)}")
            if 'solar_to_ev_kwh' in df.columns:
                stoev_sum = df['solar_to_ev_kwh'].sum()
                stoev_max = df['solar_to_ev_kwh'].max()
                stoev_nonzero = (df['solar_to_ev_kwh'] > 0).sum()
                print(f"Solar to EV - sum: {stoev_sum:.2f}, max: {stoev_max:.2f}, non-zero hours: {stoev_nonzero}/{len(df)}")
            if 'grid_used_kwh' in df.columns:
                grid_sum = df['grid_used_kwh'].sum()
                grid_max = df['grid_used_kwh'].max()
                grid_nonzero = (df['grid_used_kwh'] > 0).sum()
                print(f"Grid Used - sum: {grid_sum:.2f}, max: {grid_max:.2f}, non-zero hours: {grid_nonzero}/{len(df)}")
            if 'energy_kwh' in df.columns:
                solar_sum = df['energy_kwh'].sum()
                solar_max = df['energy_kwh'].max()
                print(f"Solar Generated - sum: {solar_sum:.2f}, max: {solar_max:.2f}")
            print(f"Time range: {df['time'].min()} to {df['time'].max()}")
            print(f"==============================\n")
            
            # Weather graph
            weather_ax = self.weather_fig.add_subplot(111)
            if 'time' in df.columns and 'ghi' in df.columns:
                times = pd.to_datetime(df['time'])
                weather_ax.plot(times, df['ghi'], label='Solar Irradiance', color='orange', linewidth=2)
                weather_ax.fill_between(times, 0, df['ghi'], alpha=0.3, color='orange')
                weather_ax.set_xlabel('Time', fontsize=10)
                weather_ax.set_ylabel('Irradiance (W/m²)', color='orange', fontsize=10)
                weather_ax.tick_params(axis='y', labelcolor='orange', labelsize=8)
                weather_ax.tick_params(axis='x', labelsize=8)
                weather_ax.grid(True, alpha=0.3)
                
                weather_ax_twin = weather_ax.twinx()
                if 'cloud_cover' in df.columns:
                    weather_ax_twin.plot(times, df['cloud_cover'], label='Cloud Cover', 
                                       color='gray', alpha=0.5, linestyle='--')
                    weather_ax_twin.set_ylabel('Cloud Cover (%)', color='gray', fontsize=10)
                    weather_ax_twin.tick_params(axis='y', labelcolor='gray', labelsize=8)
                
                weather_ax.set_title('Weather & Solar Irradiance', fontsize=11, fontweight='bold')
                
                # Format x-axis dates better
                if len(times) > 0:
                    weather_ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d %H:%M'))
                    weather_ax.xaxis.set_major_locator(mdates.HourLocator(interval=max(3, len(times)//8)))
                    plt.setp(weather_ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
                
                self.weather_fig.tight_layout()
            
            # Energy flow graph
            energy_ax = self.energy_fig.add_subplot(111)
            if 'time' in df.columns:
                times = pd.to_datetime(df['time'])
                
                # Get charging window info to highlight charging period
                from datetime import datetime, timedelta
                
                current_time = None
                departure_time = None
                
                # Use available_hours to determine charging window period
                if len(times) > 0 and available_hours > 0:
                    # Current time is when data starts (or first data point)
                    current_time = times.iloc[0]
                    # Departure time is current + available hours
                    departure_time = current_time + timedelta(hours=available_hours)
                    
                    # Make sure departure doesn't exceed data range
                    if departure_time > times.iloc[-1]:
                        departure_time = times.iloc[-1]
                
                # Use dual y-axes: left for cumulative, right for hourly
                energy_ax_left = energy_ax  # Primary axis for cumulative values
                energy_ax_right = energy_ax.twinx()  # Secondary axis for hourly values
                
                # Highlight charging window period (shaded area) - on primary axis
                if current_time and departure_time:
                    energy_ax_left.axvspan(current_time, departure_time, alpha=0.15, color='yellow', 
                                          label='Charging Window', zorder=1)
                
                # Plot Solar Generated as cumulative (line) - primary axis (left)
                if 'energy_kwh' in df.columns:
                    solar_cumsum = df['energy_kwh'].cumsum()
                    energy_ax_left.plot(times, solar_cumsum, label='Solar Generated (Cumulative)', 
                                       color='green', linewidth=2.5, zorder=5)
                    energy_ax_left.set_ylabel('Cumulative Energy (kWh)', fontsize=10, color='green')
                    energy_ax_left.tick_params(axis='y', labelcolor='green', labelsize=8)
                
                # Plot Solar to EV as overlay line - RIGHT axis (hourly scale)
                if 'solar_to_ev_kwh' in df.columns:
                    solar_to_ev_data = df['solar_to_ev_kwh']
                    if solar_to_ev_data.sum() > 0 or solar_to_ev_data.max() > 0:
                        energy_ax_right.plot(times, solar_to_ev_data, label='Solar to EV (Hourly)', 
                                            color='lightgreen', linewidth=2.5, linestyle='-', marker='o', 
                                            markersize=5, zorder=6, alpha=1.0)
                
                # Set right axis label
                energy_ax_right.set_ylabel('Hourly Energy (kWh)', fontsize=10, color='blue')
                energy_ax_right.tick_params(axis='y', labelcolor='blue', labelsize=8)
                
                # Plot cumulative EV charged - LEFT axis (cumulative scale)
                if 'ev_charging_kwh' in df.columns:
                    ev_cumsum = df['ev_charging_kwh'].cumsum()
                    if ev_cumsum.max() > 0:
                        energy_ax_left.plot(times, ev_cumsum, label='EV Charged (Cumulative)', 
                                           color='darkblue', linewidth=2, linestyle='--', zorder=4)
                
                energy_ax_left.set_xlabel('Time', fontsize=10)
                energy_ax_left.set_title('Energy Flow Over Time', fontsize=11, fontweight='bold')
                
                # Combine legends from both axes - horizontal layout at bottom (outside plot area)
                lines1, labels1 = energy_ax_left.get_legend_handles_labels()
                lines2, labels2 = energy_ax_right.get_legend_handles_labels()
                energy_ax_left.legend(lines1 + lines2, labels1 + labels2, loc='upper center', 
                                     bbox_to_anchor=(0.5, -0.12), ncol=4, fontsize=7, frameon=True, 
                                     fancybox=True, shadow=True)
                
                # Adjust layout to make room for legend at bottom
                self.energy_fig.subplots_adjust(bottom=0.15)  # More space at bottom for legend and labels
                
                energy_ax_left.grid(True, alpha=0.3)
                energy_ax_left.tick_params(axis='x', labelsize=8)
                
                # Format x-axis dates better (use left axis for x-axis formatting)
                if len(times) > 0:
                    energy_ax_left.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d\n%H:%M'))  # Add newline for better spacing
                    energy_ax_left.xaxis.set_major_locator(mdates.HourLocator(interval=max(3, len(times)//8)))
                    plt.setp(energy_ax_left.xaxis.get_majorticklabels(), rotation=0, ha='center', fontsize=8)
                
                self.energy_fig.tight_layout()
        else:
            # Placeholder if no data
            weather_ax = self.weather_fig.add_subplot(111)
            weather_ax.text(0.5, 0.5, 'No weather data', ha='center', va='center')
            
            energy_ax = self.energy_fig.add_subplot(111)
            energy_ax.text(0.5, 0.5, 'No energy data', ha='center', va='center')
        
        # Refresh canvases
        self.pie_canvas.draw()
        self.weather_canvas.draw()
        self.energy_canvas.draw()


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Set modern color palette
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(240, 240, 240))
    app.setPalette(palette)
    
    window = ModernMainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

