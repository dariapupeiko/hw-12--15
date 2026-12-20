"""Run deterministic local ETL checks without requiring an Airflow scheduler."""
import json
import shutil
import tempfile
from pathlib import Path
from wine_mlops import etl

def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp)
        day = "20261220"
        raw = etl.raw_path(day, data)
        raw.parent.mkdir(parents=True)
        shutil.copyfile(Path(__file__).resolve().parents[2] / "hw15/examples/wine_measurements.csv", raw)
        extracted = etl.extract(day, data)
        transformed = etl.transform(day, data)
        loaded = etl.load(day, data)
        again = etl.load(day, data)
        checks = {
            "extract reads all six example rows": extracted["rows"] == 6,
            "invalid and duplicate rows are removed": transformed["invalid"] == 2 and transformed["duplicates"] == 1 and transformed["rows_out"] == 3,
            "warehouse receives cleaned records": loaded["rows"] == 3,
            "loading the same partition is idempotent": again["rows"] == 3,
        }
        report = {"homework": "hw15", "checks": checks, "passed": all(checks.values()),
                  "extract": extracted, "transform": transformed, "load": loaded}
        out = Path(__file__).resolve().parents[2] / "hw15/etl-check.json"
        out.write_text(json.dumps(report, indent=2) + "\n")
        for name, passed in checks.items():
            print(f"{'PASS' if passed else 'FAIL'} {name}")
        print(f"report: {out}")
        return 0 if report["passed"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
