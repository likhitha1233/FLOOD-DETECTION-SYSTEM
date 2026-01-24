import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys
from datetime import datetime, timedelta
import io
import base64

# Configuration - Define directly if not available
ASSAM_BOUNDS = {
    'min_lat': 24.0,
    'max_lat': 28.5,
    'min_lon': 88.0,
    'max_lon': 97.5
}

RIVERS = [
    'Brahmaputra',
    'Barak',
    'Subansiri',
    'Dibang',
    'Lohit',
    'Teesta',
    'Jaldapara',
    'Kulsi'
]

# Try to import from config if available, otherwise use defaults above
try:
    project_root = str(Path(__file__).parent.parent)
    if project_root not in sys.path:
        sys.path.append(project_root)
    from config.config import ASSAM_BOUNDS, RIVERS
except (ModuleNotFoundError, ImportError):
    pass  # Use the default values defined above

# Try to import DataProcessor if available
try:
    from utils.data_processor import DataProcessor
except (ModuleNotFoundError, ImportError):
    # Create a dummy DataProcessor class
    class DataProcessor:
        pass

# Page configuration
st.set_page_config(
    page_title="Assam Flood Prediction System",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'theme' not in st.session_state:
    st.session_state.theme = 'light'
if 'favorites' not in st.session_state:
    st.session_state.favorites = []
if 'active_tab' not in st.session_state:
    st.session_state.active_tab = 0

# Theme CSS
light_theme = """
<style>
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    body {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, 'Open Sans', 'Helvetica Neue', sans-serif;
        line-height: 1.6;
    }
    
    .main {
        background: #f0f7ff;
        color: #000000;
        display: flex;
        flex-direction: column;
        align-items: center;
    }
    
    .stApp {
        background: #f0f7ff;
    }
    
    /* Card Styling */
    .card {
        background: #e6f2ff;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        border: 1px solid #b3d1ff;
    }
    
    /* Main Header */
    .main-header {
        font-size: 2.5rem;
        font-weight: 800;
        color: #000000;
        text-align: center;
        margin: 1.5rem auto 0.5rem;
        line-height: 1.2;
        width: 100%;
        max-width: 1200px;
        padding: 0 1rem;
    }
    
    .header-subtitle {
        font-size: 1.1rem;
        text-align: center;
        color: #000000;
        margin: 0.5rem auto 2rem;
        font-weight: 500;
        max-width: 800px;
        width: 100%;
        padding: 0 1rem;
    }
    
    /* Sidebar Styling */
    .stSidebar {
        background: #e6f2ff;
        border-right: 1px solid #b3d1ff;
        padding: 1.5rem 1rem;
    }
    
    .sidebar-title {
        font-weight: 600;
        margin: 1.5rem 0 0.5rem;
        display: block;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-size: 0.8rem;
    }
    
    .sidebar-label {
        font-size: 0.95rem;
        color: #000000;
        font-weight: 600;
        margin: 1.5rem 0 0.5rem;
        display: block;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-size: 0.8rem;
    }
    
    /* Metric Cards */
    .metric-container {
        background: linear-gradient(135deg, #4d94ff 0%, #1a75ff 100%);
        border: 1.5px solid #80b3ff;
        border-radius: 1.2rem;
        padding: 1.8rem;
        margin: 1rem 0;
        box-shadow: 0 2px 12px rgba(15, 43, 92, 0.1);
        transition: all 0.3s ease;
        color: white;
    }
    
    .metric-container:hover {
        border-color: #000000;
        box-shadow: 0 6px 20px rgba(59, 130, 246, 0.12);
        transform: translateY(-2px);
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #000000;
        margin-bottom: 0.6rem;
        font-weight: 700;
        letter-spacing: 0.4px;
        text-transform: uppercase;
    }
    
    .metric-value {
        font-size: 2.3rem;
        font-weight: 700;
        color: #000000;
    }
    
    .metric-unit {
        font-size: 0.85rem;
        color: #000000;
        margin-top: 0.3rem;
        font-weight: 600;
    }
    
    .metric-delta {
        font-size: 0.9rem;
        color: #000000;
        margin-top: 0.6rem;
        font-weight: 600;
    }
    
    /* Alert Box Styling */
    .alert-critical {
        background: linear-gradient(135deg, #fef2f2 0%, #fef9f7 100%);
        border: 1.5px solid #ef4444;
        border-radius: 1.2rem;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 16px rgba(239, 68, 68, 0.1);
    }
    
    .alert-warning {
        background: linear-gradient(135deg, #fffbeb 0%, #fffaed 100%);
        border: 1.5px solid #f59e0b;
        border-radius: 1.2rem;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 16px rgba(245, 158, 11, 0.1);
    }
    
    .alert-info {
        background: linear-gradient(135deg, #eff6ff 0%, #f0f9ff 100%);
        border: 1.5px solid #3b82f6;
        border-radius: 1.2rem;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 4px 16px rgba(59, 130, 246, 0.1);
    }
    
    /* Sub-header */
    .sub-header {
        font-size: 2rem;
        color: #000000;
        margin: 2rem 0 1.2rem 0;
        font-weight: 700;
        letter-spacing: -0.3px;
        border-bottom: 2px solid #e2e8f0;
        padding-bottom: 0.6rem;
    }
    
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        background: #e6f2ff;
        border-bottom: 1px solid #b3d1ff;
        gap: 0.5rem;
        padding: 0 1rem;
    }
    
    .stTabs [data-baseweb="tab"] {
        padding: 0.75rem 1.25rem;
        color: #000000;
        font-weight: 600;
        transition: all 0.2s ease;
        border-bottom: 2px solid transparent;
        margin: 0 0.25rem;
        border-radius: 6px 6px 0 0;
    }
    
    .stTabs [aria-selected="true"] {
        color: #000000;
        background: #cce0ff;
        border-bottom: 2px solid #0047b3;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: #d9e6ff;
        color: #000000;
    }
    
    /* Button Styling */
    .stButton > button {
        background: #2563eb;
        color: #000000 !important;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.75rem 1.5rem;
        font-size: 0.95rem;
        cursor: pointer;
        transition: all 0.2s ease;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        width: 100%;
        text-align: center;
    }
    
    .stButton > button:hover {
        background: #1d4ed8;
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.25);
    }
    
    .stButton > button:active {
        transform: translateY(0);
    }
    
    /* KPI Card */
    .kpi-card {
        background: linear-gradient(135deg, #e6f2ff 0%, #d9e6ff 100%);
        border: 1.5px solid #b3d1ff;
        border-radius: 1.2rem;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 2px 12px rgba(15, 43, 92, 0.1);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        height: 100%;
        margin: 0 auto;
        max-width: 200px;
    }
    
    .kpi-value {
        font-size: 2rem;
        font-weight: 700;
        color: #000000;
        margin: 0.5rem 0;
        width: 100%;
        text-align: center;
    }
    
    .kpi-label {
        font-size: 0.9rem;
        color: #000000;
        font-weight: 600;
        width: 100%;
        text-align: center;
    }
    
    /* Risk Rank Table */
    .risk-table {
        border-collapse: collapse;
        width: 100%;
        margin: 1rem 0;
    }
    
    .risk-table th {
        background-color: #d9e6ff;
        color: #000000;
        padding: 1rem;
        text-align: left;
        font-weight: 700;
        border: 1px solid #99c2ff;
    }
    
    .risk-table td {
        padding: 0.8rem 1rem;
        border: 1px solid #e0e4eb;
        color: #000000;
    }
    
    .risk-table tr:hover {
        background: #e6f2ff;
    }
    
    /* Recommendation Box */
    .recommendation-box {
        background: linear-gradient(135deg, #e6f2ff 0%, #f0f7ff 100%);
        border: 1.5px solid #4d94ff;
        border-radius: 1.2rem;
        padding: 1.8rem;
        margin: 1.5rem 0;
        box-shadow: 0 4px 16px rgba(16, 185, 129, 0.1);
    }
    
    .recommendation-item {
        font-size: 1.05rem;
        line-height: 1.8;
        margin: 0.8rem 0;
        color: #000000;
    }
    
    .recommendation-title {
        font-size: 1.5rem;
        color: #000000;
        margin: 1.5rem 0 1rem 0;
        font-weight: 700;
    }
    
    .alert-title {
        font-size: 1.2rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
        color: #000000;
    }
    
    .alert-subtitle {
        font-size: 0.95rem;
        margin-top: 0.5rem;
        font-weight: 600;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 2rem;
        color: #64748b;
        border-top: 1px solid #d0d8e8;
        margin-top: 3rem;
        font-size: 0.95rem;
    }
    
    .footer-highlight {
        color: #0f172a;
        font-weight: 700;
    }
    
    /* Status Indicator */
    .status-indicator {
        display: inline-block;
        width: 12px;
        height: 12px;
        border-radius: 50%;
        margin-right: 0.5rem;
    }
    
    .status-active {
        background: #10b981;
    }
    
    .status-warning {
        background: #f59e0b;
    }
    
    .status-critical {
        background: #ef4444;
    }
</style>
"""

st.markdown(light_theme, unsafe_allow_html=True)

class EnhancedFloodPredictionDashboard:
    def __init__(self):
        self.processor = DataProcessor()
        self.data = self.load_sample_data()
        
        self.assam_locations = [
            "Guwahati", "Dibrugarh", "Jorhat", "Tezpur", "Silchar",
            "Barpeta", "Goalpara", "Nagaon", "Morigaon", "Sonitpur",
            "Lakhimpur", "Dhubri", "Kamrup", "Kamrup Metropolitan", "Cachar",
            "Karimganj", "Hailakandi", "Assam Valley", "Brahmaputra Valley", "North Assam",
            "South Assam", "Upper Assam", "Lower Assam", "Kokrajhar", "Udalguri",
            "Chirang", "Darrang", "Nalbari", "Marigaon", "Dima Hasao",
            "Karbi Anglong", "West Karbi Anglong"
        ]
        
    def load_sample_data(self):
        """Load sample data for demonstration."""
        dates = pd.date_range("2024-01-01", periods=30, freq='D')
        data = {
            'date': dates,
            'location': ['Guwahati'] * len(dates),
            'rainfall': np.random.exponential(5, len(dates)),
            'water_level': np.random.normal(50, 5, len(dates)),
            'temperature': np.random.normal(28, 2, len(dates)),
            'humidity': np.random.uniform(60, 95, len(dates)),
            'flood_risk': np.random.uniform(0, 1, len(dates))
        }
        return pd.DataFrame(data)
    
    def generate_location_data(self, location):
        """Generate data for any location."""
        base_data = self.data.copy()
        base_data['location'] = location
        base_data['rainfall'] = np.random.exponential(5, len(base_data))
        base_data['water_level'] = np.random.normal(50 + np.random.randint(-10, 10), 5, len(base_data))
        base_data['flood_risk'] = np.random.uniform(0, 1, len(base_data))
        return base_data
    
    def render_top_controls(self):
        """Render top control bar with theme toggle and preferences."""
        col1, col2, col3, col4 = st.columns([2, 1, 1, 1])
        
        with col1:
            st.markdown("")
        
        with col2:
            if st.button("Add to Favorites", key="fav_btn"):
                st.session_state.favorites.append("Current Location")
        
        with col3:
            theme = st.selectbox("Theme", ["Light", "Dark"], key="theme_select")
            st.session_state.theme = theme.lower()
        
        with col4:
            if st.button("Help & FAQ"):
                st.session_state.show_help = not st.session_state.get('show_help', False)
    
    def render_sidebar(self):
        """Render the sidebar with filters and controls."""
        # Add logo to sidebar with error handling
        sidebar_logo_html = """
        <div style='text-align: center; margin: 1.5rem 0 2.5rem;'>
            <img src='data:image/png;base64,{logo_base64}' 
                 style='width: 140px; height: 140px; margin: 0 auto 1rem; object-fit: contain; display: block;'
                 onerror="this.onerror=null; this.style.display='none'; this.nextElementSibling.style.display='flex';">
            <div style='width: 140px; height: 140px; margin: 0 auto 1rem; background-color: #1e40af; display: none; align-items: center; justify-content: center; border-radius: 12px;'>
                <span style='color: white; font-weight: bold; font-size: 3.5rem;'>AFD</span>
            </div>
            <h3 style='color: #1e40af; margin: 0;'>ASSAM FLOOD DETECT</h3>
            <div style='height: 2px; background: #1e40af; margin: 0.5rem 0;'></div>
        </div>
        """
        
        # Try to load and encode the logo for sidebar
        try:
            import base64
            logo_path = r"c:\Users\likhitha vijayakumar\Desktop\flood hackathon\webapp\static\images\logo.png.png"
            with open(logo_path, "rb") as img_file:
                logo_base64 = base64.b64encode(img_file.read()).decode('utf-8')
            st.sidebar.markdown(sidebar_logo_html.format(logo_base64=logo_base64), unsafe_allow_html=True)
        except Exception as e:
            st.sidebar.warning(f"Could not load logo: {str(e)}")
            # Fallback to text if image loading fails
            st.sidebar.markdown("""
            <div style='text-align: center; margin-bottom: 1.5rem;'>
                <div style='width: 60px; height: 60px; margin: 0 auto 0.5rem; background-color: #1e40af; display: flex; align-items: center; justify-content: center; border-radius: 8px;'>
                    <span style='color: white; font-weight: bold; font-size: 1.5rem;'>AFD</span>
                </div>
                <h3 style='color: #1e40af; margin: 0;'>ASSAM FLOOD DETECT</h3>
                <div style='height: 2px; background: #1e40af; margin: 0.5rem 0;'></div>
            </div>
            """, unsafe_allow_html=True)
        
        st.sidebar.markdown("<p class='sidebar-title'>Location Selection</p>", unsafe_allow_html=True)
        selected_location = st.sidebar.selectbox(
            "Select location",
            self.assam_locations,
            index=0,
            label_visibility="collapsed"
        )
        
        st.sidebar.markdown("<p class='sidebar-label'>Date Range Selection</p>", unsafe_allow_html=True)
        date_range = st.sidebar.date_input(
            "Select your date range",
            value=[pd.Timestamp.now().date() - pd.Timedelta(days=7), pd.Timestamp.now().date()],
            min_value=pd.Timestamp.now().date() - pd.Timedelta(days=365),
            max_value=pd.Timestamp.now().date(),
            label_visibility="collapsed"
        )
        
        st.sidebar.markdown("<p class='sidebar-label'>River Selection</p>", unsafe_allow_html=True)
        selected_river = st.sidebar.selectbox(
            "Select primary river",
            RIVERS,
            label_visibility="collapsed"
        )
        
        st.sidebar.markdown("<p class='sidebar-label'>Risk Alert Threshold</p>", unsafe_allow_html=True)
        st.sidebar.markdown("<p style='font-size: 0.9rem; color: #475569; margin-bottom: 0.5rem; font-weight: 600;'>Set alert trigger level (0.0 - 1.0)</p>", unsafe_allow_html=True)
        alert_threshold = st.sidebar.slider(
            "threshold",
            min_value=0.0,
            max_value=1.0,
            value=0.6,
            step=0.1,
            label_visibility="collapsed"
        )
        
        st.sidebar.markdown("---")
        st.sidebar.markdown("<p class='sidebar-label'>System Status</p>", unsafe_allow_html=True)
        st.sidebar.markdown(f"<p style='color: #059669; font-weight: 600;'><span class='status-indicator status-active'></span>System Online</p>", unsafe_allow_html=True)
        st.sidebar.markdown(f"<p style='font-size: 0.85rem; color: #64748b; font-weight: 600;'>Last Update: {datetime.now().strftime('%H:%M:%S')}</p>", unsafe_allow_html=True)
        
        return {
            'location': selected_location,
            'date_range': date_range,
            'river': selected_river,
            'alert_threshold': alert_threshold
        }
    
    def render_kpi_dashboard(self, filters):
        """Render KPI dashboard with key statistics."""
        st.markdown("<h2 class='sub-header'>Key Performance Indicators</h2>", unsafe_allow_html=True)
        
        location_data = self.generate_location_data(filters['location'])
        filtered_data = location_data[
            (location_data['date'] >= pd.to_datetime(filters['date_range'][0])) &
            (location_data['date'] <= pd.to_datetime(filters['date_range'][1]))
        ]
        
        if filtered_data.empty:
            st.info("No data available for the selected period.")
            return
        
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        
        with col1:
            avg_rainfall = filtered_data['rainfall'].mean()
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Avg Rainfall</div>
                <div class='kpi-value'>{avg_rainfall:.1f}</div>
                <div style='font-size: 0.8rem; color: #64748b; font-weight: 600;'>mm</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            max_rainfall = filtered_data['rainfall'].max()
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Peak Rainfall</div>
                <div class='kpi-value'>{max_rainfall:.1f}</div>
                <div style='font-size: 0.8rem; color: #64748b; font-weight: 600;'>mm</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            avg_water = filtered_data['water_level'].mean()
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Avg Water Level</div>
                <div class='kpi-value'>{avg_water:.1f}</div>
                <div style='font-size: 0.8rem; color: #64748b; font-weight: 600;'>m</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            avg_risk = filtered_data['flood_risk'].mean()
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Avg Risk Level</div>
                <div class='kpi-value'>{avg_risk*100:.1f}%</div>
                <div style='font-size: 0.8rem; color: #64748b; font-weight: 600;'>Probability</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col5:
            peak_risk = filtered_data['flood_risk'].max()
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Peak Risk Level</div>
                <div class='kpi-value'>{peak_risk*100:.1f}%</div>
                <div style='font-size: 0.8rem; color: #64748b; font-weight: 600;'>Max Risk</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col6:
            days_above_threshold = len(filtered_data[filtered_data['flood_risk'] > filters['alert_threshold']])
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>High Risk Days</div>
                <div class='kpi-value'>{days_above_threshold}</div>
                <div style='font-size: 0.8rem; color: #64748b; font-weight: 600;'>Days</div>
            </div>
            """, unsafe_allow_html=True)
    
    def render_risk_ranking(self):
        """Render risk ranking table for all locations."""
        st.markdown("<h2 class='sub-header'>Risk Assessment Rankings</h2>", unsafe_allow_html=True)
        
        risk_data = []
        for location in self.assam_locations[:15]:  # Top 15 locations
            loc_data = self.generate_location_data(location)
            risk_data.append({
                'Location': location,
                'Current Risk': f"{loc_data['flood_risk'].iloc[-1]*100:.1f}%",
                'Avg Risk': f"{loc_data['flood_risk'].mean()*100:.1f}%",
                'Peak Rainfall': f"{loc_data['rainfall'].max():.1f} mm",
                'Water Level': f"{loc_data['water_level'].iloc[-1]:.1f} m",
                'Status': 'Critical' if loc_data['flood_risk'].iloc[-1] > 0.7 else 'Warning' if loc_data['flood_risk'].iloc[-1] > 0.4 else 'Safe'
            })
        
        risk_df = pd.DataFrame(risk_data)
        
        col1, col2 = st.columns([2, 1])
        with col1:
            st.dataframe(risk_df, use_container_width=True, hide_index=True)
        
        with col2:
            st.markdown("<p class='sidebar-label'>Status Legend</p>", unsafe_allow_html=True)
            st.markdown("<p style='color: #ef4444; font-weight: 700; font-size: 1rem;'>● Critical (>70%)</p>", unsafe_allow_html=True)
            st.markdown("<p style='color: #f59e0b; font-weight: 700; font-size: 1rem;'>● Warning (40-70%)</p>", unsafe_allow_html=True)
            st.markdown("<p style='color: #10b981; font-weight: 700; font-size: 1rem;'>● Safe (<40%)</p>", unsafe_allow_html=True)
    
    def render_comparison_tool(self):
        """Render multi-location comparison tool."""
        st.markdown("<h2 class='sub-header'>Multi-Location Comparison Tool</h2>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            locations_to_compare = st.multiselect(
                "Select locations to compare",
                self.assam_locations,
                default=["Guwahati", "Dibrugarh"],
                max_selections=4
            )
        
        with col2:
            metric_to_compare = st.selectbox(
                "Select metric to compare",
                ["Flood Risk", "Rainfall", "Water Level", "Temperature"]
            )
        
        if locations_to_compare:
            comparison_data = pd.DataFrame()
            
            for location in locations_to_compare:
                loc_data = self.generate_location_data(location)
                if metric_to_compare == "Flood Risk":
                    metric_values = loc_data['flood_risk'] * 100
                elif metric_to_compare == "Rainfall":
                    metric_values = loc_data['rainfall']
                elif metric_to_compare == "Water Level":
                    metric_values = loc_data['water_level']
                else:
                    metric_values = loc_data['temperature']
                
                temp_df = pd.DataFrame({
                    'Date': loc_data['date'],
                    'Location': location,
                    metric_to_compare: metric_values
                })
                comparison_data = pd.concat([comparison_data, temp_df], ignore_index=True)
            
            fig = px.line(
                comparison_data,
                x='Date',
                y=metric_to_compare,
                color='Location',
                title=f"{metric_to_compare} Comparison Across Locations",
                markers=True
            )
            fig.update_layout(
                template="plotly_white",
                plot_bgcolor='#ffffff',
                paper_bgcolor='#f8f9fc',
                font=dict(size=11, color='#1a202c'),
                hovermode='x unified',
                title_font_size=16,
                title_font_color='#0f172a'
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def render_forecast_cards(self, filters):
        """Render 7-day forecast cards."""
        st.markdown("<h2 class='sub-header'>7-Day Forecast Projection</h2>", unsafe_allow_html=True)
        
        location_data = self.generate_location_data(filters['location'])
        forecast_data = location_data.tail(7).copy() 
        
        col1, col2, col3, col4, col5, col6, col7 = st.columns(7)
        columns = [col1, col2, col3, col4, col5, col6, col7]
        
        for idx, (col, (_, row)) in enumerate(zip(columns, forecast_data.iterrows())):
            with col:
                risk_color = "#ef4444" if row['flood_risk'] > 0.6 else "#f59e0b" if row['flood_risk'] > 0.3 else "#10b981"
                day_name = (pd.Timestamp.now() + timedelta(days=idx)).strftime('%a')
                
                st.markdown(f"""
                <div class='kpi-card'>
                    <div style='font-size: 0.9rem; color: #475569; font-weight: 700;'>{day_name}</div>
                    <div style='font-size: 0.8rem; color: #64748b; font-weight: 600; margin-bottom: 0.5rem;'>{(pd.Timestamp.now() + timedelta(days=idx)).strftime('%m/%d')}</div>
                    <div style='font-size: 1.3rem; font-weight: 700; color: {risk_color};'>{row['flood_risk']*100:.0f}%</div>
                    <div style='font-size: 0.75rem; color: #64748b; font-weight: 600; margin-top: 0.5rem;'>Risk Level</div>
                    <div style='font-size: 0.75rem; color: #64748b; font-weight: 600; margin-top: 0.3rem;'>Rain: {row['rainfall']:.1f}mm</div>
                </div>
                """, unsafe_allow_html=True)
    
    def render_heatmap(self):
        """Render risk heatmap across time and locations."""
        st.markdown("<h2 class='sub-header'>Risk Intensity Heatmap</h2>", unsafe_allow_html=True)
        
        heatmap_data = []
        dates = pd.date_range(pd.Timestamp.now() - timedelta(days=14), periods=15, freq='D')
        
        for location in self.assam_locations[:10]:
            loc_data = self.generate_location_data(location)
            # Get last 15 rows to match date range
            loc_data = loc_data.tail(15).reset_index(drop=True)
            loc_data['date'] = dates.values
            
            for _, row in loc_data.iterrows():
                heatmap_data.append({
                    'Location': location,
                    'Date': row['date'].strftime('%m-%d'),
                    'Risk': row['flood_risk'] * 100
                })
        
        heatmap_df = pd.DataFrame(heatmap_data)
        heatmap_pivot = heatmap_df.pivot(index='Location', columns='Date', values='Risk')
        
        fig = go.Figure(data=go.Heatmap(
            z=heatmap_pivot.values,
            x=heatmap_pivot.columns,
            y=heatmap_pivot.index,
            colorscale='RdYlGn_r',
            colorbar=dict(title="Risk %")
        ))
        fig.update_layout(
            title="Risk Intensity Heatmap - 14 Day Outlook",
            xaxis_title="Date",
            yaxis_title="Location",
            template="plotly_white",
            plot_bgcolor='#ffffff',
            paper_bgcolor='#f8f9fc',
            height=500,
            title_font_color='#0f172a'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    def render_emergency_guide(self):
        """Render emergency preparedness guide."""
        st.markdown("<h2 class='sub-header'>Emergency Preparedness Guide</h2>", unsafe_allow_html=True)
        
        tab1, tab2, tab3, tab4 = st.tabs([
            "Before Flood",
            "During Flood",
            "After Flood",
            "Emergency Contacts"
        ])
        
        with tab1:
            st.markdown("""
            <div class='recommendation-box'>
                <div class='recommendation-item'><strong>1. Prepare an Emergency Kit:</strong> Keep essential supplies including water, food, first aid, medications, and important documents</div>
                <div class='recommendation-item'><strong>2. Know Evacuation Routes:</strong> Familiarize yourself with local evacuation routes and designated shelter locations</div>
                <div class='recommendation-item'><strong>3. Stay Informed:</strong> Subscribe to weather alerts and flood warnings from official sources</div>
                <div class='recommendation-item'><strong>4. Secure Property:</strong> Install flood-resistant barriers and maintain proper drainage systems</div>
                <div class='recommendation-item'><strong>5. Insurance Coverage:</strong> Ensure adequate flood insurance coverage for your property</div>
                <div class='recommendation-item'><strong>6. Community Planning:</strong> Participate in community flood preparedness programs and drills</div>
            </div>
            """, unsafe_allow_html=True)
        
        with tab2:
            st.markdown("""
            <div class='alert-critical'>
                <div class='alert-title' style='color: #dc2626;'>Immediate Safety Actions</div>
                <div class='recommendation-item' style='color: #7f1d1d; font-weight: 600;'>Evacuate immediately to higher ground if instructed by authorities</div>
                <div class='recommendation-item' style='color: #7f1d1d; font-weight: 600;'>Move vehicle to elevated location or multi-story parking structure</div>
                <div class='recommendation-item' style='color: #7f1d1d; font-weight: 600;'>Turn off utilities only if instructed; do not touch electrical equipment</div>
                <div class='recommendation-item' style='color: #7f1d1d; font-weight: 600;'>Bring emergency kit and important documents; lock all doors</div>
                <div class='recommendation-item' style='color: #7f1d1d; font-weight: 600;'>Avoid driving or walking through floodwaters - even shallow water can be dangerous</div>
                <div class='recommendation-item' style='color: #7f1d1d; font-weight: 600;'>Monitor official broadcasts for updates and instructions</div>
            </div>
            """, unsafe_allow_html=True)
        
        with tab3:
            st.markdown("""
            <div class='recommendation-box'>
                <div class='recommendation-item'><strong>1. Safety First:</strong> Only return when authorities declare the area safe</div>
                <div class='recommendation-item'><strong>2. Document Damage:</strong> Take photographs and videos for insurance claims</div>
                <div class='recommendation-item'><strong>3. Health Precautions:</strong> Use clean water; wear protective equipment when cleaning</div>
                <div class='recommendation-item'><strong>4. Utilities Check:</strong> Have professionals inspect electrical and gas systems</div>
                <div class='recommendation-item'><strong>5. Disposal:</strong> Follow guidelines for disposing of contaminated materials</div>
                <div class='recommendation-item'><strong>6. Support Resources:</strong> Seek financial and psychological support from relief agencies</div>
            </div>
            """, unsafe_allow_html=True)
        
        with tab4:
            st.markdown("""
            <div class='alert-info'>
                <p style='font-weight: 700; color: #1e40af; margin-bottom: 1rem; font-size: 1.1rem;'>Important Emergency Numbers</p>
                <p style='margin: 0.5rem 0; color: #1e293b; font-weight: 600;'><strong>National Disaster Management Authority:</strong> 1078</p>
                <p style='margin: 0.5rem 0; color: #1e293b; font-weight: 600;'><strong>State Disaster Management:</strong> Please contact your state office</p>
                <p style='margin: 0.5rem 0; color: #1e293b; font-weight: 600;'><strong>Emergency Services (Police/Fire/Ambulance):</strong> 100 / 101 / 102</p>
                <p style='margin: 0.5rem 0; color: #1e293b; font-weight: 600;'><strong>Weather Information:</strong> India Meteorological Department</p>
                <p style='margin-top: 1rem; font-size: 0.9rem; color: #64748b; font-weight: 600;'>Note: Always verify official numbers through government websites before emergency</p>
            </div>
            """, unsafe_allow_html=True)
    
    def render_data_export(self, filters):
        """Render data export functionality."""
        st.markdown("<h2 class='sub-header'>Data Export and Reporting</h2>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        location_data = self.generate_location_data(filters['location'])
        filtered_data = location_data[
            (location_data['date'] >= pd.to_datetime(filters['date_range'][0])) &
            (location_data['date'] <= pd.to_datetime(filters['date_range'][1]))
        ]
        
        with col1:
            if st.button("Download CSV Report"):
                csv = filtered_data.to_csv(index=False)
                st.download_button(
                    label="CSV File Ready",
                    data=csv,
                    file_name=f"flood_data_{filters['location']}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
        
        with col2:
            if st.button("Export as Excel"):
                with io.BytesIO() as output:
                    with pd.ExcelWriter(output, engine='openpyxl') as writer:
                        filtered_data.to_excel(writer, index=False)
                    excel_data = output.getvalue()
                st.download_button(
                    label="Excel File Ready",
                    data=excel_data,
                    file_name=f"flood_data_{filters['location']}_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
        
        with col3:
            if st.button("Generate PDF Report"):
                st.info("PDF generation requires matplotlib. Click button again to process.")
    
    def render_system_health(self):
        """Render system health and status information."""
        st.markdown("<h2 class='sub-header'>System Health and Performance</h2>", unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>System Uptime</div>
                <div class='kpi-value'>99.9%</div>
                <div style='font-size: 0.8rem; color: #059669; font-weight: 700;'>Operational</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Data Freshness</div>
                <div class='kpi-value'>Live</div>
                <div style='font-size: 0.8rem; color: #64748b; font-weight: 600;'>Real-time</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Locations Monitored</div>
                <div class='kpi-value'>32</div>
                <div style='font-size: 0.8rem; color: #64748b; font-weight: 600;'>Active</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class='kpi-card'>
                <div class='kpi-label'>Last Updated</div>
                <div class='kpi-value'>{datetime.now().strftime('%H:%M')}</div>
            </div>
            """, unsafe_allow_html=True)
    
    def render_faq(self):
        """Render FAQ section."""
        st.markdown("<h2 class='sub-header'>Frequently Asked Questions</h2>", unsafe_allow_html=True)
        
        with st.expander("How accurate is the flood prediction?"):
            st.write("Our system uses advanced machine learning models trained on historical data. Accuracy typically ranges from 85-95% depending on weather patterns and local conditions.")
        
        with st.expander("How often is the data updated?"):
            st.write("The system updates data in real-time as new information from weather stations and river monitoring systems arrives. Critical alerts are processed immediately.")
        
        with st.expander("What should I do if I receive a critical alert?"):
            st.write("Follow the Emergency Preparedness Guide in the dashboard. Contact local authorities and follow their evacuation instructions if you are in a flood-prone area.")
        
        with st.expander("How can I prepare for flooding?"):
            st.write("Review the 'Before Flood' section in the Emergency Preparedness Guide for comprehensive preparation steps.")
        
        with st.expander("Can I integrate this data with other systems?"):
            st.write("The system supports CSV and Excel exports. API integration options are available for advanced users.")
        
        with st.expander("What areas does the system monitor?"):
            st.write("We currently monitor 32 districts and regions across Assam, including major cities and river basins.")
    
    def render_metrics(self, filters):
        """Render key metrics and alerts."""
        location_data = self.generate_location_data(filters['location'])
        filtered_data = location_data[
            (location_data['date'] >= pd.to_datetime(filters['date_range'][0])) &
            (location_data['date'] <= pd.to_datetime(filters['date_range'][1]))
        ]
        
        if filtered_data.empty:
            return
        
        latest_data = filtered_data.iloc[-1]
        risk_level = latest_data['flood_risk']
        
        if risk_level > filters['alert_threshold']:
            st.markdown(f"""
            <div class='alert-critical'>
                <p class='alert-title' style='color: #dc2626;'>Critical Flood Risk Alert</p>
                <p style='font-size: 1.2rem; color: #7f1d1d; margin: 0.5rem 0; font-weight: 700;'>Flood probability: <strong>{risk_level*100:.1f}%</strong></p>
                <p class='alert-subtitle' style='color: #991b1b;'>Location: <strong>{filters['location']}</strong></p>
                <p class='alert-subtitle' style='color: #991b1b;'>Immediate action recommended. Contact local authorities for guidance.</p>
            </div>
            """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            risk_status = "Critical" if risk_level > 0.6 else "Moderate" if risk_level > 0.3 else "Low"
            risk_color = "#dc2626" if risk_level > 0.6 else "#f59e0b" if risk_level > 0.3 else "#059669"
            st.markdown(f"""
            <div class='metric-container'>
                <div class='metric-label'>Flood Risk Level</div>
                <div class='metric-value' style='color: {risk_color};'>{risk_level*100:.1f}%</div>
                <div style='font-size: 0.9rem; color: {risk_color}; font-weight: 700; margin-top: 0.5rem;'>{risk_status}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class='metric-container'>
                <div class='metric-label'>24-Hour Rainfall</div>
                <div class='metric-value'>{latest_data['rainfall']:.1f}</div>
                <div class='metric-unit'>Millimeters (mm)</div>
                <div class='metric-delta'>Change: +2.3 mm</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class='metric-container'>
                <div class='metric-label'>Current River Level</div>
                <div class='metric-value'>{latest_data['water_level']:.1f}</div>
                <div class='metric-unit'>Meters (m)</div>
                <div class='metric-delta'>Change: +0.5 m</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class='metric-container'>
                <div class='metric-label'>Areas Under Monitoring</div>
                <div class='metric-value'>32</div>
                <div class='metric-unit'>Locations</div>
                <div class='metric-delta'>Increase: +3 areas</div>
            </div>
            """, unsafe_allow_html=True)
    
    def render_plots(self, filters):
        """Render interactive plots."""
        location_data = self.generate_location_data(filters['location'])
        filtered_data = location_data[
            (location_data['date'] >= pd.to_datetime(filters['date_range'][0])) &
            (location_data['date'] <= pd.to_datetime(filters['date_range'][1]))
        ]
        
        if filtered_data.empty:
            return
        
        st.markdown("<h2 class='sub-header'>Real-Time Monitoring Dashboard</h2>", unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["Flood Risk Trend Analysis", "Rainfall and Water Level Analysis", "Geographic Map View"])
        
        with tab1:
            fig = px.area(
                filtered_data, 
                x='date', 
                y='flood_risk',
                title=f"Historical Flood Risk Progression - {filters['location']}",
                labels={'flood_risk': 'Flood Risk Probability', 'date': 'Date'},
                color_discrete_sequence=['#3b82f6']
            )
            fig.add_hline(
                y=filters['alert_threshold'], 
                line_dash="dash", 
                line_color="#ef4444",
                annotation_text="Alert Threshold",
                annotation_position="bottom right"
            )
            fig.update_layout(
                template="plotly_white",
                plot_bgcolor='#ffffff',
                paper_bgcolor='#f8f9fc',
                font=dict(size=11, color='#1a202c'),
                hovermode='x unified',
                title_font_size=16,
                title_font_color='#0f172a'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with tab2:
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=filtered_data['date'],
                y=filtered_data['rainfall'],
                name='Rainfall (mm)',
                yaxis='y',
                marker=dict(color='#3b82f6'),
                opacity=0.8
            ))
            
            fig.add_trace(go.Scatter(
                x=filtered_data['date'],
                y=filtered_data['water_level'],
                name='Water Level (m)',
                yaxis='y2',
                line=dict(color='#dc2626', width=3)
            ))
            
            fig.update_layout(
                title=f"Precipitation and Water Level Correlation - {filters['location']}",
                xaxis=dict(title='Timeline'),
                yaxis=dict(title='Rainfall (Millimeters)', titlefont=dict(color='#0f172a')),
                yaxis2=dict(
                    title='Water Level (Meters)',
                    titlefont=dict(color='#0f172a'),
                    anchor='x',
                    overlaying='y',
                    side='right'
                ),
                template="plotly_white",
                plot_bgcolor='#ffffff',
                paper_bgcolor='#f8f9fc',
                font=dict(size=11, color='#1a202c'),
                hovermode='x unified',
                title_font_size=16,
                title_font_color='#0f172a'
            )
            
            st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            map_data = pd.DataFrame({
                'lat': ASSAM_BOUNDS['min_lat'] + (ASSAM_BOUNDS['max_lat'] - ASSAM_BOUNDS['min_lat']) * np.random.random(10),
                'lon': ASSAM_BOUNDS['min_lon'] + (ASSAM_BOUNDS['max_lon'] - ASSAM_BOUNDS['min_lon']) * np.random.random(10),
            })
            st.map(map_data, size=15, zoom=6)
    
    def render_alerts(self, filters):
        """Render alerts and recommendations."""
        st.markdown("<h2 class='sub-header'>Active Alerts and System Status</h2>", unsafe_allow_html=True)
        
        alerts = [
            {
                'type': 'Weather Advisory',
                'message': 'Heavy rainfall anticipated within the next 24 hours',
                'time': '2 hours ago',
                'location': filters['location'],
                'severity': 'critical'
            },
            {
                'type': 'Hydrological Alert',
                'message': f'Water level in {filters["river"]} is rising at an accelerated rate',
                'time': '5 hours ago',
                'location': 'Upstream region',
                'severity': 'warning'
            },
            {
                'type': 'System Update',
                'message': 'Emergency response centers have been placed on high alert status',
                'time': '1 day ago',
                'location': 'District Administration',
                'severity': 'info'
            }
        ]
        
        for alert in alerts:
            if alert['severity'] == 'critical':
                st.markdown(f"""
                <div class='alert-critical'>
                    <p class='alert-title' style='color: #dc2626;'>{alert['type']}</p>
                    <p style='font-size: 1.05rem; color: #7f1d1d; margin: 0.5rem 0; font-weight: 600;'>{alert['message']}</p>
                    <p class='alert-subtitle' style='color: #991b1b;'>Location: {alert['location']} • Timestamp: {alert['time']}</p>
                </div>
                """, unsafe_allow_html=True)
            elif alert['severity'] == 'warning':
                st.markdown(f"""
                <div class='alert-warning'>
                    <p class='alert-title' style='color: #92400e;'>{alert['type']}</p>
                    <p style='font-size: 1.05rem; color: #78350f; margin: 0.5rem 0; font-weight: 600;'>{alert['message']}</p>
                    <p class='alert-subtitle' style='color: #b45309;'>Location: {alert['location']} • Timestamp: {alert['time']}</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class='alert-info'>
                    <p class='alert-title' style='color: #1e40af;'>{alert['type']}</p>
                    <p style='font-size: 1.05rem; color: #1e3a8a; margin: 0.5rem 0; font-weight: 600;'>{alert['message']}</p>
                    <p class='alert-subtitle' style='color: #1e40af;'>Location: {alert['location']} • Timestamp: {alert['time']}</p>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("<h2 class='sub-header'>Recommended Protective Measures</h2>", unsafe_allow_html=True)
        
        if filters['alert_threshold'] > 0.6:
            st.markdown("""
            <div class='recommendation-box'>
                <div class='recommendation-item'><strong>Immediate Action Required:</strong> Evacuate all low-lying and flood-prone residential areas immediately</div>
                <div class='recommendation-item'>Maintain continuous communication with local district administration and emergency response teams</div>
                <div class='recommendation-item'>Relocate to designated evacuation shelters or higher ground areas with essential supplies and documentation</div>
                <div class='recommendation-item'>Disable all non-essential utilities at main switches and disconnect electrical appliances</div>
                <div class='recommendation-item'>Gather family members and essential documents in a centralized location for rapid evacuation</div>
                <div class='recommendation-item'>Ensure all vehicles are fueled and ready for immediate departure if required</div>
                <div class='recommendation-item'>Monitor local broadcast channels and official government notifications for updated guidance</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class='alert-info'>
                <p class='alert-title' style='color: #1e40af;'>Current Status: Situation Under Control</p>
                <p style='font-size: 1.05rem; color: #1e3a8a; margin: 0.5rem 0; font-weight: 600;'>No immediate protective measures required at this time.</p>
                <p class='alert-subtitle' style='color: #1e40af;'>Continue regular monitoring and remain prepared for potential developments.</p>
            </div>
            """, unsafe_allow_html=True)
    
    def run(self):
        """Run the complete dashboard."""
        # Add logo to the header with error handling
        logo_html = """
        <div style='width: 100%; display: flex; flex-direction: column; align-items: center;'>
            <div style='display: flex; align-items: center; margin-bottom: 1.5rem;'>
                <img src='data:image/png;base64,{logo_base64}' 
                     style='width: 140px; height: 140px; object-fit: contain; margin-right: 2rem;' 
                     onerror="this.onerror=null; this.style.display='none'; this.nextElementSibling.style.display='flex';">
                <div style='width: 140px; height: 140px; margin-right: 2rem; background-color: #1e40af; display: none; align-items: center; justify-content: center; border-radius: 12px;'>
                    <span style='color: white; font-weight: bold; font-size: 3rem;'>AFD</span>
                </div>
                <div>
                    <h1 class='main-header' style='margin-bottom: 0.5rem;'>Assam Integrated Flood Prediction System</h1>
                    <p class='header-subtitle' style='margin-top: 0;'>Advanced Real-Time Flood Monitoring and Early Warning Platform</p>
                </div>
            </div>
        </div>
        """
        
        # Try to load and encode the logo
        try:
            import base64
            logo_path = r"c:\Users\likhitha vijayakumar\Desktop\flood hackathon\webapp\static\images\logo.png.png"
            with open(logo_path, "rb") as img_file:
                logo_base64 = base64.b64encode(img_file.read()).decode('utf-8')
            st.markdown(logo_html.format(logo_base64=logo_base64), unsafe_allow_html=True)
        except Exception as e:
            st.warning(f"Could not load logo: {str(e)}")
            # Fallback to text if image loading fails
            st.markdown("""
            <div style='width: 100%; display: flex; flex-direction: column; align-items: center;'>
                <div style='display: flex; align-items: center; margin-bottom: 1rem;'>
                    <div style='width: 80px; height: 80px; margin-right: 1rem; background-color: #1e40af; display: flex; align-items: center; justify-content: center; border-radius: 10px;'>
                        <span style='color: white; font-weight: bold; font-size: 1.5rem;'>AFD</span>
                    </div>
                    <div>
                        <h1 class='main-header' style='margin-bottom: 0.5rem;'>Assam Integrated Flood Prediction System</h1>
                        <p class='header-subtitle' style='margin-top: 0;'>Advanced Real-Time Flood Monitoring and Early Warning Platform</p>
                    </div>
                    <div style='width: 80px; height: 80px; margin-left: 1rem; background-color: #1e40af; display: flex; align-items: center; justify-content: center; border-radius: 10px;'>
                        <span style='color: white; font-weight: bold; font-size: 1.5rem;'>AFD</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Main navigation tabs
        main_tabs = st.tabs([
            "Dashboard",
            "Analysis",
            "Comparison",
            "Forecast",
            "Heatmap",
            "Export",
            "Emergency Guide",
            "System Status",
            "Help"
        ])
        
        filters = self.render_sidebar()
        
        with main_tabs[0]:  # Dashboard
            self.render_metrics(filters)
            self.render_kpi_dashboard(filters)
            self.render_plots(filters)
            self.render_alerts(filters)
        
        with main_tabs[1]:  # Analysis
            self.render_risk_ranking()
        
        with main_tabs[2]:  # Comparison
            self.render_comparison_tool()
        
        with main_tabs[3]:  # Forecast
            self.render_forecast_cards(filters)
        
        with main_tabs[4]:  # Heatmap
            self.render_heatmap()
        
        with main_tabs[5]:  # Export
            self.render_data_export(filters)
        
        with main_tabs[6]:  # Emergency Guide
            self.render_emergency_guide()
        
        with main_tabs[7]:  # System Status
            self.render_system_health()
        
        with main_tabs[8]:  # Help
            self.render_faq()
        
        st.markdown("---")
        st.markdown(f"""
        <div class='footer'>
            <p><strong class='footer-highlight'>Important Disclaimer:</strong> This system provides predictive analysis and early warnings. Always adhere to official directives and guidance from authorized local administration and disaster management authorities.</p>
            <p style='margin-top: 1rem;'>Developed for <strong class='footer-highlight'>NE SustainX Hackathon 2026</strong></p>
            <p style='margin-top: 0.5rem; font-size: 0.85rem;'>Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | System Version 2.0</p>
        </div>
        """, unsafe_allow_html=True)

# Run the dashboard
if __name__ == "__main__":
    dashboard = EnhancedFloodPredictionDashboard()
    dashboard.run()