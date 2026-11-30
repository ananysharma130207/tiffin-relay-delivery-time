"""Additional request-schema tests for the delivery prediction API.

These tests complement tests/test_anany.py by checking boundary values,
required fields, enum choices, and rejection of unexpected input.
"""

import pytest
from fastapi.testclient import TestClient

from app.main import Batch, app

client = TestClient(app)

VALID_BATCH = {
    "distance_km": 10.0,
    "tiffins": 5,
    "handovers": 2,
    "wait_at_station_min": 10.0,
    "rider_age": 25,
    "temp_c": 28.0,
    "transport": "bicycle",
    "route_zone": "Suburb",
}


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("distance_km", 0),
        ("distance_km", 35.01),
        ("temp_c", 4.99),
        ("temp_c", 55.01),
        ("tiffins", 0),
        ("handovers", -1),
        ("wait_at_station_min", -0.1),
        ("rider_age", 13),
        ("rider_age", 91),
    ],
)
def test_batch_rejects_values_outside_constraints(field, value):
    with pytest.raises(ValueError):
        Batch(**{**VALID_BATCH, field: value})


@pytest.mark.parametrize("field,value", [
    ("distance_km", 35),
    ("temp_c", 5),
    ("temp_c", 55),
    ("tiffins", 1),
    ("handovers", 0),
    ("rider_age", 14),
    ("rider_age", 90),
])
def test_batch_accepts_inclusive_boundary_values(field, value):
    batch = Batch(**{**VALID_BATCH, field: value})
    assert getattr(batch, field) == value


def test_batch_rejects_unknown_fields():
    with pytest.raises(ValueError):
        Batch(**{**VALID_BATCH, "unexpected": "value"})


def test_predict_rejects_missing_required_feature():
    payload = dict(VALID_BATCH)
    payload.pop("route_zone")
    response = client.post("/predict", json=payload)
    assert response.status_code == 422


def test_predict_rejects_invalid_enum_value():
    payload = {**VALID_BATCH, "transport": "helicopter"}
    response = client.post("/predict", json=payload)
    assert response.status_code == 422
