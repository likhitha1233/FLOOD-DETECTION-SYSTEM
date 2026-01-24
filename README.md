# Assam Flood Detection & Forecasting System

An AI/ML-powered solution for early flood detection and prediction in Assam, India.

## Features
- 12-24 hour flood prediction
- Real-time monitoring of weather and river levels
- Risk assessment and alert system
- Interactive dashboard for visualization
- API for integration with other systems

## Project Structure
```
.
├── data/               # Data collection and storage
├── models/            # ML models and training code
├── api/               # FastAPI backend
├── webapp/            # Streamlit dashboard
├── notebooks/         # Jupyter notebooks for EDA and prototyping
├── config/            # Configuration files
├── utils/             # Utility functions
├── requirements.txt   # Python dependencies
└── README.md          # Project documentation
```

## Setup
1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up environment variables (see `.env.example`)
4. Run the web app: `streamlit run webapp/app.py`

## Data Sources
- IMD (India Meteorological Department)
- CWC (Central Water Commission)
- NASA EarthData
- Sentinel Hub
- Local IoT sensors (if available)
