"""Shared flood alert rule.

Matches the Arduino sketch: HIGH when all three distance readings are
strictly below the threshold, otherwise LOW.
"""

DEFAULT_THRESHOLD_CM = 50.0


def assess_risk(distances_cm, threshold=DEFAULT_THRESHOLD_CM):
    """Return "HIGH" or "LOW" for three distance readings in cm."""
    distances = list(distances_cm)
    if len(distances) != 3:
        raise ValueError("exactly three distance readings are required")
    if threshold <= 0:
        raise ValueError("threshold must be greater than zero")
    if any(distance < 0 for distance in distances):
        raise ValueError("distance readings must be non-negative")
    if all(distance < threshold for distance in distances):
        return "HIGH"
    return "LOW"
