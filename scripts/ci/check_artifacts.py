#!/usr/bin/env python3
"""Guard the joblib model and the submission artefacts that the API ships.

Run from the repository root:  python scripts/ci/check_artifacts.py

These are the hand-off points between the MLOps stages: the pipeline writes
models/model.joblib and predictions/holdout_predictions.csv, and the service
loads them. A silent mismatch here (a feature renamed in config.yaml, a
holdout row dropped, findings.yaml edited by hand) would only surface in
production, so fail the build instead.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def fail(msg: str) -> None:
    print(f"check_artifacts: {msg}", file=sys.stderr)
    sys.exit(1)


def load_yaml(path: Path) -> dict:
    import yaml

    with open(path) as fh:
        return yaml.safe_load(fh)


def main() -> None:
    import joblib

    cfg = load_yaml(ROOT / "config.yaml")
    expected_features = cfg["numeric_features"] + cfg["categorical_features"]

    bundle_path = ROOT / cfg["paths"]["model_export"]
    if not bundle_path.exists():
        fail(f"{bundle_path.relative_to(ROOT)} is missing; run the predict stage")
    bundle = joblib.load(bundle_path)
    for key in ("model", "features", "version"):
        if key not in bundle:
            fail(f"model bundle has no '{key}' key")
    if bundle["features"] != expected_features:
        fail("model features do not match config.yaml: "
             f"{bundle['features']} != {expected_features}")
    print(f"check_artifacts: model v{bundle['version']} features match config.yaml")

    holdout = ROOT / cfg["paths"]["holdout"]
    preds = ROOT / cfg["paths"]["predictions"]
    with open(holdout, newline="") as fh:
        holdout_ids = [row[cfg["id_column"]] for row in csv.DictReader(fh)]
    with open(preds, newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != ["record_id", "prediction"]:
            fail(f"{preds.name} columns are {reader.fieldnames}, expected ['record_id', 'prediction']")
        rows = list(reader)
    if len(rows) != len(holdout_ids):
        fail(f"{preds.name} has {len(rows)} rows, holdout has {len(holdout_ids)}")
    if {r["record_id"] for r in rows} != set(holdout_ids):
        fail(f"{preds.name} record_ids do not match the holdout file")
    for r in rows:
        try:
            float(r["prediction"])
        except ValueError:
            fail(f"non-numeric prediction for {r['record_id']}: {r['prediction']!r}")
    print(f"check_artifacts: {len(rows)} holdout predictions, ids and columns match")

    findings = load_yaml(ROOT / "findings.yaml")
    if findings.get("group_id") != "G220" or findings.get("problem_id") != "MP098":
        fail("findings.yaml group_id/problem_id are wrong")
    if findings["monitoring"]["decision"] not in ("promote", "keep"):
        fail("findings.yaml monitoring.decision must be 'promote' or 'keep'")
    for kind, entry in findings["data_issues"].items():
        if "present" not in entry:
            fail(f"findings.yaml data_issues.{kind} has no 'present' flag")
    print("check_artifacts: findings.yaml is complete")

    print(json.dumps({"model_version": bundle["version"], "holdout_rows": len(rows)}))
    print("check_artifacts: all pipeline artefacts are consistent")


if __name__ == "__main__":
    main()
