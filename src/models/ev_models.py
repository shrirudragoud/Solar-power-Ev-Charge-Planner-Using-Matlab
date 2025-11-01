"""
EV Model Database - Standard EV specifications
"""

# EV Database: Make, Model, Battery Capacity (kWh), Efficiency (kWh/km), Type
EV_DATABASE = {
    # Tesla Models
    "Tesla Model 3 Standard": {"battery_capacity": 60, "efficiency": 0.15, "type": "Sedan"},
    "Tesla Model 3 Long Range": {"battery_capacity": 75, "efficiency": 0.15, "type": "Sedan"},
    "Tesla Model Y": {"battery_capacity": 75, "efficiency": 0.17, "type": "SUV"},
    "Tesla Model S": {"battery_capacity": 100, "efficiency": 0.18, "type": "Sedan"},
    "Tesla Model X": {"battery_capacity": 100, "efficiency": 0.20, "type": "SUV"},
    
    # Chevrolet
    "Chevrolet Bolt EV": {"battery_capacity": 66, "efficiency": 0.16, "type": "Hatchback"},
    "Chevrolet Bolt EUV": {"battery_capacity": 66, "efficiency": 0.17, "type": "SUV"},
    
    # Nissan
    "Nissan Leaf (40 kWh)": {"battery_capacity": 40, "efficiency": 0.17, "type": "Hatchback"},
    "Nissan Leaf (60 kWh)": {"battery_capacity": 60, "efficiency": 0.17, "type": "Hatchback"},
    "Nissan Ariya": {"battery_capacity": 87, "efficiency": 0.19, "type": "SUV"},
    
    # Ford
    "Ford Mustang Mach-E": {"battery_capacity": 88, "efficiency": 0.19, "type": "SUV"},
    "Ford F-150 Lightning": {"battery_capacity": 131, "efficiency": 0.25, "type": "Truck"},
    
    # Volkswagen
    "VW ID.4": {"battery_capacity": 77, "efficiency": 0.18, "type": "SUV"},
    "VW ID.3": {"battery_capacity": 58, "efficiency": 0.16, "type": "Hatchback"},
    
    # Hyundai/Kia
    "Hyundai Kona Electric": {"battery_capacity": 64, "efficiency": 0.16, "type": "SUV"},
    "Kia EV6": {"battery_capacity": 77, "efficiency": 0.18, "type": "SUV"},
    "Hyundai IONIQ 5": {"battery_capacity": 77, "efficiency": 0.18, "type": "SUV"},
    
    # BMW
    "BMW i4": {"battery_capacity": 83, "efficiency": 0.18, "type": "Sedan"},
    "BMW iX": {"battery_capacity": 111, "efficiency": 0.22, "type": "SUV"},
    
    # Mercedes
    "Mercedes EQS": {"battery_capacity": 108, "efficiency": 0.19, "type": "Sedan"},
    "Mercedes EQC": {"battery_capacity": 80, "efficiency": 0.20, "type": "SUV"},
    
    # Audi
    "Audi e-tron": {"battery_capacity": 95, "efficiency": 0.21, "type": "SUV"},
    "Audi Q4 e-tron": {"battery_capacity": 82, "efficiency": 0.19, "type": "SUV"},
    
    # Rivian
    "Rivian R1T": {"battery_capacity": 135, "efficiency": 0.24, "type": "Truck"},
    "Rivian R1S": {"battery_capacity": 135, "efficiency": 0.24, "type": "SUV"},
    
    # Polestar
    "Polestar 2": {"battery_capacity": 78, "efficiency": 0.18, "type": "Sedan"},
    
    # Lucid
    "Lucid Air": {"battery_capacity": 112, "efficiency": 0.17, "type": "Sedan"},
    
    # Custom/Other
    "Custom": {"battery_capacity": 0, "efficiency": 0, "type": "Custom"},
}

def get_ev_specs(ev_model: str) -> dict:
    """
    Get EV specifications from database
    
    Args:
        ev_model: Name of EV model
        
    Returns:
        Dictionary with battery_capacity, efficiency, and type
    """
    return EV_DATABASE.get(ev_model, EV_DATABASE["Custom"])

def list_ev_models() -> list:
    """Return list of all available EV models"""
    return list(EV_DATABASE.keys())

