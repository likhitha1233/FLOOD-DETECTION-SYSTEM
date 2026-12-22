from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = Path(__file__).resolve().parent.parent / "webapp" / "app.py"


def test_dashboard_runs_and_shows_simulated_data_banner():
    app = AppTest.from_file(str(APP_PATH), default_timeout=30)
    app.run()
    assert not app.exception
    assert any("SIMULATED DATA" in warning.value for warning in app.warning)
