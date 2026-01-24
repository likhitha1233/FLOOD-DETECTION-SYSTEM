import os
import requests
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Union
import logging
from pathlib import Path
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import rasterio
from rasterio.plot import show
import geopandas as gpd
from shapely.geometry import Point

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataCollector:
    """Class for collecting flood-related data from various sources."""
    
    def __init__(self, data_dir: Union[str, Path] = None):
        """Initialize the DataCollector.
        
        Args:
            data_dir: Directory to store collected data
        """
        self.data_dir = Path(data_dir) if data_dir else Path(__file__).parent.parent / 'data'
        self.raw_dir = self.data_dir / 'raw'
        self.processed_dir = self.data_dir / 'processed'
        
        # Create directories if they don't exist
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        
        # API endpoints (these should be moved to config in production)
        self.imd_api_url = "https://mausam.imd.gov.in/"
        self.cwc_api_url = "http://www.india-water.gov.in/"
        self.sentinel_hub_url = "https://scihub.copernicus.eu/"
        
        # Load configuration
        self.load_config()
    
    def load_config(self) -> None:
        """Load configuration from environment variables."""
        self.imd_api_key = os.getenv('IMD_API_KEY', '')
        self.sentinel_username = os.getenv('SENTINEL_HUB_USERNAME', '')
        self.sentinel_password = os.getenv('SENTINEL_HUB_PASSWORD', '')
    
    def fetch_imd_rainfall_data(self, 
                              start_date: str, 
                              end_date: str, 
                              location: str) -> pd.DataFrame:
        """Fetch rainfall data from IMD.
        
        Args:
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            location: Location name or coordinates
            
        Returns:
            DataFrame containing rainfall data
        """
        logger.info(f"Fetching IMD rainfall data for {location} from {start_date} to {end_date}")
        
        try:
            # In a real implementation, this would make an API call to IMD
            # For now, we'll return sample data
            date_range = pd.date_range(start=start_date, end=end_date, freq='D')
            data = {
                'date': date_range,
                'location': [location] * len(date_range),
                'rainfall_mm': np.random.exponential(5, len(date_range)),
                'temperature_c': np.random.normal(28, 5, len(date_range)),
                'humidity_percent': np.random.uniform(60, 95, len(date_range)),
                'wind_speed_kmh': np.random.uniform(5, 20, len(date_range))
            }
            
            df = pd.DataFrame(data)
            
            # Save raw data
            self._save_data(df, 'imd_rainfall', 'raw')
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching IMD data: {str(e)}")
            return pd.DataFrame()
    
    def fetch_cwc_water_levels(self, 
                             start_date: str, 
                             end_date: str, 
                             station_id: str) -> pd.DataFrame:
        """Fetch water level data from Central Water Commission.
        
        Args:
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            station_id: CWC station ID
            
        Returns:
            DataFrame containing water level data
        """
        logger.info(f"Fetching CWC water level data for station {station_id} from {start_date} to {end_date}")
        
        try:
            # In a real implementation, this would make an API call to CWC
            # For now, we'll return sample data
            date_range = pd.date_range(start=start_date, end=end_date, freq='H')
            data = {
                'timestamp': date_range,
                'station_id': [station_id] * len(date_range),
                'water_level_m': np.random.normal(50, 5, len(date_range)).cumsum(),
                'discharge_cumecs': np.random.normal(1000, 200, len(date_range)),
                'status': np.random.choice(['Normal', 'Alert', 'Warning', 'Danger'], 
                                        len(date_range), 
                                        p=[0.7, 0.15, 0.1, 0.05])
            }
            
            df = pd.DataFrame(data)
            
            # Save raw data
            self._save_data(df, f'cwc_water_level_{station_id}', 'raw')
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching CWC data: {str(e)}")
            return pd.DataFrame()
    
    def fetch_sentinel_imagery(self, 
                             start_date: str, 
                             end_date: str, 
                             bbox: Tuple[float, float, float, float],
                             max_cloud_cover: float = 30.0) -> List[str]:
        """Fetch satellite imagery from Sentinel Hub.
        
        Args:
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            bbox: Bounding box (min_lon, min_lat, max_lon, max_lat)
            max_cloud_cover: Maximum allowed cloud cover percentage
            
        Returns:
            List of downloaded image paths
        """
        logger.info(f"Fetching Sentinel imagery for bbox {bbox} from {start_date} to {end_date}")
        
        try:
            # In a real implementation, this would authenticate with Sentinel Hub
            # and download the imagery
            # For now, we'll simulate the process
            
            # Simulate finding available images
            num_images = np.random.randint(1, 5)
            image_paths = []
            
            for i in range(num_images):
                # Generate a random date within the range
                rand_date = pd.to_datetime(start_date) + timedelta(
                    days=np.random.randint(0, (pd.to_datetime(end_date) - pd.to_datetime(start_date)).days)
                )
                
                # Create a mock image file
                img_name = f"sentinel_{rand_date.strftime('%Y%m%d')}_{i}.tif"
                img_path = self.raw_dir / 'satellite' / img_name
                img_path.parent.mkdir(exist_ok=True)
                
                # Create a simple GeoTIFF with random data
                # In a real implementation, this would be actual satellite data
                meta = {
                    'driver': 'GTiff',
                    'dtype': 'float32',
                    'count': 4,  # RGB + NIR
                    'width': 100,
                    'height': 100,
                    'crs': 'EPSG:4326',
                    'transform': None,
                    'nodata': -9999
                }
                
                with rasterio.open(img_path, 'w', **meta) as dst:
                    for band in range(1, 5):
                        dst.write(np.random.rand(100, 100).astype('float32'), band)
                
                image_paths.append(str(img_path))
                logger.info(f"Downloaded {img_name}")
            
            return image_paths
            
        except Exception as e:
            logger.error(f"Error fetching Sentinel imagery: {str(e)}")
            return []
    
    def fetch_flood_forecast(self, 
                           location: str, 
                           forecast_days: int = 3) -> pd.DataFrame:
        """Fetch flood forecast for a location.
        
        Args:
            location: Location name or coordinates
            forecast_days: Number of days to forecast
            
        Returns:
            DataFrame containing flood forecast
        """
        logger.info(f"Fetching flood forecast for {location} for next {forecast_days} days")
        
        try:
            # In a real implementation, this would fetch from a forecast API
            # For now, we'll generate sample forecast data
            now = datetime.now()
            hours = forecast_days * 24
            timestamps = [now + timedelta(hours=i) for i in range(hours)]
            
            # Generate sample forecast data
            base_risk = np.random.uniform(0.1, 0.3)  # Base risk level
            
            # Add some variation to the risk level
            risk_trend = np.linspace(0, 0.2, hours)  # Increasing trend
            noise = np.random.normal(0, 0.05, hours)
            risk_levels = np.clip(base_risk + risk_trend + noise, 0, 1)
            
            data = {
                'timestamp': timestamps,
                'location': [location] * hours,
                'risk_level': risk_levels,
                'water_level_forecast': np.random.normal(50, 5, hours).cumsum(),
                'rainfall_forecast': np.random.exponential(2, hours),
                'confidence': np.clip(0.7 + np.random.normal(0, 0.1, hours), 0.5, 1.0)
            }
            
            df = pd.DataFrame(data)
            
            # Save forecast data
            self._save_data(df, f'flood_forecast_{location.lower().replace(" ", "_")}', 'processed')
            
            return df
            
        except Exception as e:
            logger.error(f"Error fetching flood forecast: {str(e)}")
            return pd.DataFrame()
    
    def fetch_all_data(self, 
                      start_date: str, 
                      end_date: str, 
                      location: str,
                      station_id: str = None,
                      bbox: Tuple[float, float, float, float] = None) -> Dict[str, pd.DataFrame]:
        """Fetch all available data from different sources.
        
        Args:
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            location: Location name or coordinates
            station_id: CWC station ID (optional)
            bbox: Bounding box for satellite imagery (optional)
            
        Returns:
            Dictionary containing data from all sources
        """
        results = {}
        
        # Use ThreadPoolExecutor to fetch data in parallel
        with ThreadPoolExecutor(max_workers=3) as executor:
            # Submit all data fetching tasks
            future_rainfall = executor.submit(
                self.fetch_imd_rainfall_data, 
                start_date, end_date, location
            )
            
            future_water_level = executor.submit(
                self.fetch_cwc_water_levels,
                start_date, end_date, station_id or 'default_station'
            )
            
            future_forecast = executor.submit(
                self.fetch_flood_forecast,
                location
            )
            
            # Get results as they complete
            for future in as_completed([future_rainfall, future_water_level, future_forecast]):
                try:
                    result = future.result()
                    if 'rainfall' in str(future):
                        results['rainfall'] = result
                    elif 'water' in str(future):
                        results['water_level'] = result
                    elif 'forecast' in str(future):
                        results['forecast'] = result
                except Exception as e:
                    logger.error(f"Error in data collection: {str(e)}")
        
        # Fetch satellite imagery if bbox is provided
        if bbox:
            results['satellite_imagery'] = self.fetch_sentinel_imagery(
                start_date, end_date, bbox
            )
        
        return results
    
    def _save_data(self, 
                  df: pd.DataFrame, 
                  name: str, 
                  data_type: str = 'raw',
                  format: str = 'parquet') -> str:
        """Save data to disk.
        
        Args:
            df: DataFrame to save
            name: Base name for the file
            data_type: 'raw' or 'processed'
            format: File format ('parquet', 'csv', 'json')
            
        Returns:
            Path to the saved file
        """
        try:
            # Determine the directory
            if data_type == 'raw':
                save_dir = self.raw_dir
            else:
                save_dir = self.processed_dir
            
            # Create the directory if it doesn't exist
            save_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate the file path
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{name}_{timestamp}.{format}"
            filepath = save_dir / filename
            
            # Save the data in the specified format
            if format == 'parquet':
                df.to_parquet(filepath, index=False)
            elif format == 'csv':
                df.to_csv(filepath, index=False)
            elif format == 'json':
                df.to_json(filepath, orient='records')
            else:
                raise ValueError(f"Unsupported format: {format}")
            
            logger.info(f"Saved {data_type} data to {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error saving data: {str(e)}")
            return ""

# Example usage
if __name__ == "__main__":
    # Initialize the data collector
    collector = DataCollector()
    
    # Define parameters
    start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    end_date = datetime.now().strftime('%Y-%m-%d')
    location = "Guwahati, Assam"
    station_id = "ASM001"
    bbox = (91.5, 26.0, 92.0, 26.5)  # Example bounding box
    
    # Fetch all data
    data = collector.fetch_all_data(
        start_date=start_date,
        end_date=end_date,
        location=location,
        station_id=station_id,
        bbox=bbox
    )
    
    # Print the results
    for key, value in data.items():
        if isinstance(value, pd.DataFrame):
            print(f"\n{key.upper()} DATA (first 5 rows):")
            print(value.head())
        else:
            print(f"\n{key.upper()}:")
            print(value)
