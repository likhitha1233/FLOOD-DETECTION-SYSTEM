import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / 'data'
MODELS_DIR = BASE_DIR / 'models'

# Data sources
IMD_API_URL = "https://mausam.imd.gov.in/"
CWC_API_URL = "http://www.india-water.gov.in/"
NASA_EARTHDATA_URL = "https://earthdata.nasa.gov/"
SENTINEL_HUB_URL = "https://scihub.copernicus.eu/"

# API Keys (load from environment variables)
IMD_API_KEY = os.getenv('IMD_API_KEY', '')
NASA_EARTHDATA_KEY = os.getenv('NASA_EARTHDATA_KEY', '')
SENTINEL_HUB_CLIENT_ID = os.getenv('SENTINEL_HUB_CLIENT_ID', '')
SENTINEL_HUB_CLIENT_SECRET = os.getenv('SENTINEL_HUB_CLIENT_SECRET', '')

# Model parameters
MODEL_PARAMS = {
    'sequence_length': 24,  # hours of historical data to consider
    'prediction_horizon': 24,  # predict next 24 hours
    'features': [
        'rainfall',
        'water_level',
        'soil_moisture',
        'temperature',
        'humidity',
        'wind_speed',
        'pressure'
    ],
    'target': 'flood_risk',
    'test_size': 0.2,
    'random_state': 42
}

# Alert thresholds
ALERT_THRESHOLDS = {
    'low': 0.3,
    'medium': 0.6,
    'high': 0.8
}

# Assam specific coordinates (bounding box)
ASSAM_BOUNDS = {
    'min_lat': 24.0,
    'max_lat': 28.0,
    'min_lon': 89.0,
    'max_lon': 96.0
}

# Major rivers in Assam
RIVERS = [
    'Brahmaputra',
    'Subansiri',
    'Manas',
    'Dibang',
    'Lohit',
    'Barak'
]
