"""Contract tests for the logging and metrics layer in app/observability.py.

These guard the observability that the Prometheus alerts and the Grafana
dashboard depend on, and the request-id correlation used to trace a
prediction through the logs.
"""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)
GOOD = {"distance_km": 12.0, "tiffins": 30, "handovers": 3, "wait_at_station_min": 10.0,
        "rider_age": 35, "temp_c": 28.0, "transport": "scooter", "route_zone": "Old City"}


def test_request_id_is_echoed():
    r = client.get("/health", headers={"x-request-id": "trace-42"})
    assert r.headers["x-request-id"] == "trace-42"


def test_request_id_is_generated_when_absent():
    r = client.get("/health")
    assert r.headers.get("x-request-id")


def test_metrics_endpoint_exposes_the_service_metrics():
    client.post("/predict", json=GOOD)
    body = client.get("/metrics").text
    for name in ("http_requests_total", "predictions_total", "predicted_minutes",
                 "prediction_input", "validation_errors_total", "model_info"):
        assert name in body


def test_rejected_field_is_counted():
    client.post("/predict", json={**GOOD, "distance_km": 99})
    assert 'validation_errors_total{field="distance_km"}' in client.get("/metrics").text


def test_prediction_is_counted_by_zone_and_transport():
    client.post("/predict", json=GOOD)
    body = client.get("/metrics").text
    assert 'predictions_total{route_zone="Old City",transport="scooter"}' in body


def test_metrics_endpoint_is_not_itself_counted():
    client.get("/metrics")
    client.get("/metrics")
    # scraping must not create an http_requests_total series for /metrics
    assert 'path="/metrics"' not in client.get("/metrics").text
