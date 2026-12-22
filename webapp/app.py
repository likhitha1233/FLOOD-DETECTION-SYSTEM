from pathlib import Path
import sys

import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from utils.data_generator import generate_readings
from utils.risk import DEFAULT_THRESHOLD_CM, assess_risk

st.set_page_config(
    page_title="Flood Early-Warning Prototype",
    page_icon="🌊",
    layout="wide",
)

st.warning(
    "SIMULATED DATA — All sensor readings on this page come from a seeded "
    "simulator. This is a prototype, not a real flood warning system."
)

logo_path = Path(__file__).resolve().parent / "static" / "images" / "logo.png.png"
if logo_path.exists():
    st.sidebar.image(str(logo_path), width=120)

st.sidebar.title("Flood Early-Warning Prototype")
st.sidebar.caption("Arduino sensor rule + simulated data")

st.title("Flood Early-Warning Prototype")
st.caption("Alerts are simulated. Do not use this dashboard for real flood warning.")

st.subheader("Check the alert rule")
st.write(
    "Risk is HIGH when all three distance readings are below the threshold. "
    "Otherwise it is LOW. This is the same rule as the Arduino sketch."
)

col1, col2, col3, col4 = st.columns(4)
distance_1 = col1.slider("Distance sensor 1 (cm)", 0, 200, 60)
distance_2 = col2.slider("Distance sensor 2 (cm)", 0, 200, 60)
distance_3 = col3.slider("Distance sensor 3 (cm)", 0, 200, 60)
threshold = col4.number_input(
    "Threshold (cm)",
    min_value=1,
    max_value=500,
    value=int(DEFAULT_THRESHOLD_CM),
    step=1,
)

level = assess_risk(
    [float(distance_1), float(distance_2), float(distance_3)],
    float(threshold),
)
if level == "HIGH":
    st.error("Risk level: HIGH — all three readings are below the threshold.")
else:
    st.success("Risk level: LOW — at least one reading is at or above the threshold.")

st.subheader("Simulated sensor history")
seed = st.number_input("Random seed", min_value=0, max_value=100000, value=42, step=1)
readings = generate_readings(
    seed=int(seed),
    count=24,
    threshold=float(threshold),
)

figure = px.line(
    readings,
    x="timestamp",
    y=["distance_1_cm", "distance_2_cm", "distance_3_cm"],
    labels={
        "timestamp": "Simulated time",
        "value": "Distance (cm)",
        "variable": "Sensor",
    },
    title="Simulated ultrasonic readings (same seed gives the same data)",
)
st.plotly_chart(figure, use_container_width=True)
st.dataframe(readings, use_container_width=True, hide_index=True)
st.caption("Every value above is simulated. No live sensor, weather or river data is used.")
