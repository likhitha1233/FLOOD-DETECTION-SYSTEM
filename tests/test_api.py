from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)


def test_health_returns_200():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_root_returns_endpoint_list():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["endpoints"] == ["/health", "/risk"]


def test_risk_high_when_all_readings_below_threshold():
    response = client.post(
        "/risk",
        json={"distances_cm": [40, 45, 30], "threshold": 50},
    )
    assert response.status_code == 200
    assert response.json() == {"level": "HIGH", "threshold": 50.0}


def test_risk_low_at_threshold_boundary():
    response = client.post(
        "/risk",
        json={"distances_cm": [40, 50, 30], "threshold": 50},
    )
    assert response.status_code == 200
    assert response.json()["level"] == "LOW"


def test_risk_uses_default_threshold():
    response = client.post("/risk", json={"distances_cm": [10, 20, 30]})
    assert response.status_code == 200
    assert response.json() == {"level": "HIGH", "threshold": 50.0}


def test_risk_custom_threshold():
    response = client.post(
        "/risk",
        json={"distances_cm": [70, 80, 90], "threshold": 100},
    )
    assert response.status_code == 200
    assert response.json() == {"level": "HIGH", "threshold": 100.0}


def test_risk_rejects_wrong_number_of_distances():
    response = client.post("/risk", json={"distances_cm": [40, 45]})
    assert response.status_code == 422


def test_risk_rejects_negative_distance():
    response = client.post("/risk", json={"distances_cm": [40, -1, 30]})
    assert response.status_code == 422


def test_risk_rejects_non_positive_threshold():
    response = client.post(
        "/risk",
        json={"distances_cm": [40, 45, 30], "threshold": 0},
    )
    assert response.status_code == 422
