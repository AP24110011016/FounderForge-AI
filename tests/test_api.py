import os

os.environ["DATABASE_URL"] = "sqlite:///./test_founderforge.db"

import pytest  # noqa: E402

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

PAYLOAD = dict(title="HostelEats", problem="Hostel students lack late-night meals", solution="Meal ordering app for hostels",
               target_customer="Hostel students", revenue_model="Fee per order", customers=300, orders_per_customer=8,
               revenue_per_order=15, interviews_done=4, team_size=2)


def test_full_flow():
    with TestClient(app) as c:
        idea = c.post("/api/ideas", json=PAYLOAD).json()
        report = c.post(f"/api/validation/{idea['id']}").json()
        assert report["data"]["financial"]["monthly_platform_revenue"] == 36000
        assert c.get(f"/api/market/{idea['id']}").status_code == 200
        assert c.get(f"/api/competitors/{idea['id']}").status_code == 200
        assert "Revenue scenario" in c.get(f"/api/reports/{report['id']}/markdown").text
        assert c.post("/api/forecasts/scenario", json={}).json()["monthly_platform_revenue"] == 36000
