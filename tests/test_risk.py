import pytest

from utils.risk import DEFAULT_THRESHOLD_CM, assess_risk


def test_high_when_all_three_are_below_the_threshold():
    assert assess_risk([40.0, 49.9, 10.0]) == "HIGH"


def test_low_when_one_reading_equals_the_threshold():
    assert assess_risk([10.0, 20.0, 50.0]) == "LOW"


def test_low_when_one_reading_is_above_the_threshold():
    assert assess_risk([10.0, 20.0, 50.1]) == "LOW"


def test_high_when_all_three_are_below_a_custom_threshold():
    assert assess_risk([70.0, 80.0, 90.0], threshold=100.0) == "HIGH"


def test_low_when_one_reading_equals_a_custom_threshold():
    assert assess_risk([70.0, 80.0, 100.0], threshold=100.0) == "LOW"


def test_default_threshold_is_50_cm():
    assert DEFAULT_THRESHOLD_CM == 50.0
    assert assess_risk([49.0, 49.0, 49.0]) == "HIGH"
    assert assess_risk([49.0, 49.0, 50.0]) == "LOW"


def test_no_echo_value_999_is_low():
    assert assess_risk([40.0, 45.0, 999.0]) == "LOW"


@pytest.mark.parametrize(
    "distances,threshold",
    [
        ([1.0, 2.0], 50.0),
        ([1.0, 2.0, 3.0, 4.0], 50.0),
        ([1.0, 2.0, 3.0], 0.0),
        ([-1.0, 2.0, 3.0], 50.0),
    ],
)
def test_invalid_input_raises_value_error(distances, threshold):
    with pytest.raises(ValueError):
        assess_risk(distances, threshold)
