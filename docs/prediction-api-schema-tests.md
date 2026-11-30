# Prediction API schema test coverage

This note documents the request-validation cases covered by the pytest suite.

## Input constraints

The `Batch` request model in `app/main.py` validates the following fields:

| Field | Accepted values |
|---|---|
| `distance_km` | Greater than 0 and at most 35 |
| `tiffins` | At least 1 |
| `handovers` | 0 or greater |
| `wait_at_station_min` | 0 or greater |
| `rider_age` | 14 through 90 |
| `temp_c` | 5 through 55 |
| `transport` | `bicycle`, `local_train`, or `scooter` |
| `route_zone` | `Central`, `Suburb`, or `Old City` |

The request model also forbids additional fields.

## Related tests

- `tests/test_anany.py` checks the health endpoint and selected client-rule rejections.
- `tests/test_anany_schema.py` exercises numeric boundary constraints, missing fields, invalid enum values, and unknown fields.

These are documentation notes only; they do not alter the API, model, data, or runtime configuration.
