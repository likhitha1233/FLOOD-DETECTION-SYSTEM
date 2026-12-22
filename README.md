# Flood Early-Warning Prototype

A prototype that combines an Arduino sensor node, a shared alert rule, a seeded
Python simulator, a Streamlit dashboard and a small FastAPI service.

**This is a prototype. Do not use it for real flood warning.**

## Real / Simulated / Not included

| Part | Status |
| --- | --- |
| Arduino sensor node | Real prototype. Sketch in `hardware/flood_node/flood_node.ino` uses 1 Arduino UNO, 3 ultrasonic sensors, an I2C LCD and a buzzer. The hardware was not run in this repository's tests. |
| Alert rule | Implemented and tested. HIGH when all three distance readings are below the threshold (default 50 cm); otherwise LOW. It matches the Arduino sketch. |
| Sensor data in dashboard and API | Simulated. The dashboard uses a seeded synthetic generator (`utils/data_generator.py`). The API only evaluates readings sent to it; it has no live data feed. |
| ML flood prediction | Not included. `experiments/lstm_flood_model.py` is an untrained reference LSTM and is not used by the app. It needs TensorFlow, which is not in `requirements.txt`. |
| IMD / CWC / NASA / Sentinel data | Not implemented. No external data source is connected. |

## Quickstart

Python 3.10+ (tested on Python 3.12).

```bash
pip install -r requirements.txt
uvicorn api.main:app --reload
streamlit run webapp/app.py
```

Run the last command in a second terminal. Run the tests with `pytest -q`.

API endpoints:

- `GET /health` returns `{"status": "healthy"}`.
- `POST /risk` takes three distances in cm and an optional threshold:
  `{"distances_cm": [40, 45, 30], "threshold": 50}`.
  The threshold defaults to 50. It returns `{"level": "HIGH", "threshold": 50.0}`.
  `level` is `HIGH` when all three distances are below the threshold, otherwise `LOW`.

## Repository tree

```
.
├── .github/workflows/ci.yml   # installs requirements.txt and runs pytest
├── LICENSE                    # MIT licence
├── README.md
├── api/                       # FastAPI: GET /health and POST /risk
├── experiments/               # untrained LSTM reference, not used by the app
├── hardware/                  # Arduino sketch, wiring notes, planned extensions
├── requirements.txt
├── tests/                     # pytest tests
├── utils/                     # alert rule and seeded simulated-data generator
└── webapp/                    # Streamlit dashboard
```

## Limitations

- Not for real flood warning. All dashboard data is simulated, and the machine
  learning part is not included.
- The API has no stored data and no prediction endpoint.
- On the Arduino, no echo returns 999 cm, which the rule treats as safe (LOW).
  See `hardware/README.md`.
- The original hardware video is not included in this repository.
