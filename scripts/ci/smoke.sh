#!/usr/bin/env bash
# Smoke-test a running MP098 API. Pass the base URL as the first argument,
# e.g.  scripts/ci/smoke.sh http://127.0.0.1:8000
# Exits non-zero if /health, /predict or the 35 km client rule misbehave.
set -euo pipefail

BASE_URL="${1:?usage: smoke.sh <base-url>}"
BASE_URL="${BASE_URL%/}"

fail() { echo "smoke: $*" >&2; exit 1; }

echo "smoke: waiting for ${BASE_URL}/health"
ok=""
for _ in $(seq 1 40); do
  if ok=$(curl -fsS --max-time 5 "${BASE_URL}/health" 2>/dev/null); then break; fi
  sleep 1
done
[ -n "$ok" ] || fail "/health never answered"
echo "$ok" | grep -q '"status": *"ok"' || fail "/health did not report status ok: $ok"
echo "smoke: health ok -> $ok"

good='{"distance_km":12,"tiffins":30,"handovers":3,"wait_at_station_min":10,"rider_age":35,"temp_c":28,"transport":"scooter","route_zone":"Old City"}'
pred=$(curl -fsS --max-time 5 -X POST "${BASE_URL}/predict" -H 'content-type: application/json' -d "$good") \
  || fail "/predict rejected a valid request"
minutes=$(echo "$pred" | sed -n 's/.*"delivery_min": *\([0-9.][0-9.]*\).*/\1/p')
[ -n "$minutes" ] || fail "/predict returned no delivery_min: $pred"
awk "BEGIN { exit !($minutes > 0) }" || fail "delivery_min was not positive: $minutes"
echo "smoke: predict ok -> ${minutes} min"

bad="${good/\"distance_km\":12/\"distance_km\":40}"
code=$(curl -s -o /dev/null -w '%{http_code}' --max-time 5 -X POST "${BASE_URL}/predict" \
  -H 'content-type: application/json' -d "$bad")
[ "$code" = "422" ] || fail "distance 40 km gave HTTP $code, expected 422"
echo "smoke: client rule ok -> 422 for 40 km"

echo "smoke: all checks passed"
