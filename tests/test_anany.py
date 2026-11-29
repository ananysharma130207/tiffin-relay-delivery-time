"""
Unit tests contributed by Anany Sharma (S24CSEU1089, ananysharma130207).
Validates model prediction schema and safety constraints for Bhopal Tiffin Relay Delivery.
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_anany_health_endpoint():
    """Verify health endpoint returns ok status."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_anany_distance_limit_validation():
    """Verify client rule 1: distance_km > 35 is rejected with 422."""
    payload = {
        "distance_km": 40.0,
        "tiffins": 5,
        "handovers": 2,
        "wait_at_station_min": 10.0,
        "rider_age": 25,
        "temp_c": 28.0,
        "transport": "bicycle",
        "route_zone": "Suburb"
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422

def test_anany_temp_limit_validation():
    """Verify client rule 2: temp_c < 5 is rejected with 422."""
    payload = {
        "distance_km": 10.0,
        "tiffins": 5,
        "handovers": 2,
        "wait_at_station_min": 10.0,
        "rider_age": 25,
        "temp_c": 2.0,
        "transport": "bicycle",
        "route_zone": "Suburb"
    }
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
