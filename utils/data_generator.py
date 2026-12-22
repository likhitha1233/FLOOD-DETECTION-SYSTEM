"""Seeded synthetic sensor data.

All values from this module are simulated. They do not come from a real
sensor, weather service or river gauge.
"""

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from utils.risk import DEFAULT_THRESHOLD_CM, assess_risk


def generate_readings(seed=42, count=24, threshold=DEFAULT_THRESHOLD_CM):
    """Generate a DataFrame of simulated ultrasonic readings.

    The same seed, count and threshold always produce the same data.
    """
    if count < 1:
        raise ValueError("count must be at least 1")

    rng = np.random.default_rng(seed)
    start = datetime(2026, 1, 1, 0, 0, 0)
    rows = []
    for index in range(count):
        distances = [round(float(value), 1) for value in rng.uniform(20.0, 100.0, size=3)]
        rows.append(
            {
                "timestamp": start + timedelta(hours=index),
                "distance_1_cm": distances[0],
                "distance_2_cm": distances[1],
                "distance_3_cm": distances[2],
                "level": assess_risk(distances, threshold),
            }
        )
    return pd.DataFrame(rows)
