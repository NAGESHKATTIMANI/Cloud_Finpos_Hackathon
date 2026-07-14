"""Minimal API smoke coverage for the hackathon demo."""

import os
from pathlib import Path

TEST_DB = Path(__file__).with_name("smoke_finops.db")
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["DEMO_MODE"] = "true"
os.environ["DEBUG"] = "false"

from fastapi.testclient import TestClient

from app.main import create_app
from app.database.connection import engine


def test_core_dashboard_endpoints_start_and_return_the_standard_envelope():
    if TEST_DB.exists():
        engine.dispose()
        TEST_DB.unlink()

    with TestClient(create_app()) as client:
        assert client.get("/health").status_code == 200

        overview = client.get("/api/v1/overview", params={"date_from": "2026-01-01", "date_to": "2026-06-30"})
        for path in ("/api/v1/overview", "/api/v1/teams/", "/api/v1/applications", "/api/v1/resources"):
            response = client.get(path, params={"date_from": "2026-01-01", "date_to": "2026-06-30"})
            assert response.status_code == 200, response.text
            body = response.json()
            assert "data" in body
            assert body["meta"]["request_id"] == response.headers["X-Request-ID"]

        teams = client.get("/api/v1/teams/", params={"date_from": "2026-01-01", "date_to": "2026-06-30"}).json()["data"]
        assert sum(team["monthly_cost_usd"] for team in teams) == overview.json()["data"]["current_month_cost"]

        error = client.get("/api/v1/teams/missing/dashboard").json()
        assert error["error"]["code"] == "NOT_FOUND"

    if TEST_DB.exists():
        engine.dispose()
        TEST_DB.unlink()
