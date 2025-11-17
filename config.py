"""
Configuration settings for Water Quality Monitoring System
"""

# Serial Port Settings
DEFAULT_PORT = None  # Auto-detect
BAUD_RATE = 115200

# Data Storage
SAVE_DATA = True
DATA_DIRECTORY = "data/sensor_logs"

# E. coli Prediction
ECOLI_THRESHOLD = 635  # cfu/100mL
DEFAULT_REACH = 4  # Reach 4 (BU area)

# Sensor Configuration
SENSORS = {
    'temperature': {
        'unit': '°C',
        'min': 0,
        'max': 40,
        'precision': 2
    },
    'ph': {
        'unit': '',
        'min': 0,
        'max': 14,
        'precision': 2
    },
    'turbidity': {
        'unit': 'NTU',
        'min': 0,
        'max': 1000,
        'precision': 2
    },
    'dissolved_oxygen': {
        'unit': 'mg/L',
        'min': 0,
        'max': 20,
        'precision': 2
    },
    'conductivity': {
        'unit': 'µS/cm',
        'min': 0,
        'max': 2000,
        'precision': 2
    }
}

# Meshtastic Settings
MESHTASTIC_TIMEOUT = 30  # seconds

# Flag Color Indicators
FLAG_COLORS = {
    'BLUE': 'Safe for boating and recreation',
    'RED': 'Potential health risks - avoid water contact'
}

# Team Information (for demo purposes)
TEAM_MEMBERS = {
    'buoyant_base': 'dmling26@bu.edu',
    'housing': 'sahagian@bu.edu',
    'sensor_electronics': 'ltanner@bu.edu',
    'pico_firmware': 'chenyij@bu.edu',
    'radio_firmware': 'Frederick Grass',
    'backend_api': 'Guillermo Ortega Vallejo'
}

PROJECT_NAME = "Water Quality Monitoring - MVP Demo"