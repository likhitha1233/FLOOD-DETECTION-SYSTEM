from utils.data_generator import generate_readings
from utils.risk import assess_risk


def test_same_seed_gives_the_same_data():
    first = generate_readings(seed=7, count=12)
    second = generate_readings(seed=7, count=12)
    assert first.equals(second)


def test_different_seed_gives_different_data():
    first = generate_readings(seed=1, count=12)
    second = generate_readings(seed=2, count=12)
    assert not first.equals(second)


def test_level_column_matches_the_alert_rule():
    readings = generate_readings(seed=3, count=24, threshold=50.0)
    for _, row in readings.iterrows():
        expected = assess_risk(
            [row["distance_1_cm"], row["distance_2_cm"], row["distance_3_cm"]],
            50.0,
        )
        assert row["level"] == expected


def test_shape_and_columns():
    readings = generate_readings(seed=0, count=5)
    assert len(readings) == 5
    assert list(readings.columns) == [
        "timestamp",
        "distance_1_cm",
        "distance_2_cm",
        "distance_3_cm",
        "level",
    ]
    assert set(readings["level"]).issubset({"HIGH", "LOW"})


def test_count_must_be_positive():
    try:
        generate_readings(count=0)
    except ValueError:
        pass
    else:
        raise AssertionError("count=0 should raise ValueError")
