import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
from pathlib import Path
import json
import logging
from typing import Dict, List, Optional, Union

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DataProcessor:
    """Class for handling data processing tasks for flood prediction."""
    
    def __init__(self, data_dir: Union[str, Path] = None):
        """Initialize the DataProcessor with data directory."""
        self.data_dir = Path(data_dir) if data_dir else Path(__file__).parent.parent / 'data'
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
    def fetch_weather_data(self, start_date: str, end_date: str, location: str) -> pd.DataFrame:
        """Fetch weather data from IMD API.
        
        Args:
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            location: Location name or coordinates
            
        Returns:
            DataFrame containing weather data
        """
        logger.info(f"Fetching weather data for {location} from {start_date} to {end_date}")
        
        # This is a placeholder for actual API call
        # In a real implementation, you would make an API request to IMD
        try:
            # Example API call (commented out as we don't have actual API key)
            # response = requests.get(
            #     f"https://mausam.imd.gov.in/api/data/weather_data",
            #     params={
            #         'start_date': start_date,
            #         'end_date': end_date,
            #         'location': location
            #     }
            # )
            # response.raise_for_status()
            # data = response.json()
            
            # For demo, return sample data
            date_range = pd.date_range(start=start_date, end=end_date)
            data = {
                'date': date_range,
                'temperature': np.random.normal(28, 5, len(date_range)),
                'rainfall': np.random.exponential(5, len(date_range)),
                'humidity': np.random.uniform(60, 95, len(date_range)),
                'wind_speed': np.random.uniform(5, 20, len(date_range)),
                'pressure': np.random.normal(1000, 10, len(date_range))
            }
            
            df = pd.DataFrame(data)
            return df
            
        except Exception as e:
            logger.error(f"Error fetching weather data: {str(e)}")
            return pd.DataFrame()
    
    def process_rainfall_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Process rainfall data by handling missing values and outliers."""
        if df.empty:
            return df
            
        # Handle missing values
        df['rainfall'] = df['rainfall'].fillna(0)
        
        # Cap extreme values (99th percentile)
        q99 = df['rainfall'].quantile(0.99)
        df['rainfall'] = np.where(df['rainfall'] > q99, q99, df['rainfall'])
        
        return df
    
    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create additional features for the model."""
        if df.empty:
            return df
            
        # Convert date to datetime if not already
        if 'date' in df.columns and not pd.api.types.is_datetime64_any_dtype(df['date']):
            df['date'] = pd.to_datetime(df['date'])
        
        # Sort by date
        df = df.sort_values('date')
        
        # Time-based features
        if 'date' in df.columns:
            df['hour'] = df['date'].dt.hour
            df['day_of_week'] = df['date'].dt.dayofweek
            df['month'] = df['date'].dt.month
        
        # Rolling statistics for rainfall
        if 'rainfall' in df.columns:
            df['rainfall_24h_avg'] = df['rainfall'].rolling(window=24, min_periods=1).mean()
            df['rainfall_72h_sum'] = df['rainfall'].rolling(window=72, min_periods=1).sum()
        
        # Lag features
        for lag in [1, 3, 6, 12, 24]:
            df[f'rainfall_lag_{lag}h'] = df['rainfall'].shift(lag)
        
        return df
    
    def save_data(self, df: pd.DataFrame, filename: str) -> bool:
        """Save processed data to file."""
        try:
            filepath = self.data_dir / filename
            df.to_parquet(filepath, index=False)
            logger.info(f"Data saved to {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error saving data: {str(e)}")
            return False
    
    def load_data(self, filename: str) -> pd.DataFrame:
        """Load processed data from file."""
        try:
            filepath = self.data_dir / filename
            if filepath.exists():
                return pd.read_parquet(filepath)
            return pd.DataFrame()
        except Exception as e:
            logger.error(f"Error loading data: {str(e)}")
            return pd.DataFrame()

# Example usage
if __name__ == "__main__":
    processor = DataProcessor()
    
    # Example: Fetch and process weather data
    weather_df = processor.fetch_weather_data(
        start_date="2025-01-01",
        end_date="2026-01-31",
        location="Guwahati"
    )
    
    if not weather_df.empty:
        weather_df = processor.process_rainfall_data(weather_df)
        weather_df = processor.create_features(weather_df)
        processor.save_data(weather_df, "processed_weather.parquet")
