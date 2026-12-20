"""Pure ETL functions used by the Airflow DAG and unit tests."""
from __future__ import annotations
import os
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.environ.get("WINE_DATA_DIR", ROOT / "data"))
FEATURES = ["alcohol", "malic_acid", "ash", "alcalinity_of_ash", "magnesium",
            "total_phenols", "flavanoids", "nonflavanoid_phenols", "proanthocyanins",
            "color_intensity", "hue", "od280_od315", "proline"]
LABELS = (0, 1, 2)

def raw_path(day: str, data_dir: Path = DATA_DIR) -> Path:
    return data_dir / "raw" / f"wine_{day}.csv"

def staged_path(day: str, data_dir: Path = DATA_DIR) -> Path:
    return data_dir / "staging" / f"{day}.csv"

def processed_path(day: str, data_dir: Path = DATA_DIR) -> Path:
    return data_dir / "processed" / f"{day}.csv"

def warehouse_path(data_dir: Path = DATA_DIR) -> Path:
    return data_dir / "warehouse.sqlite"

def extract(day: str, data_dir: Path = DATA_DIR) -> dict:
    frame = pd.read_csv(raw_path(day, data_dir), dtype=str, keep_default_na=False)
    target = staged_path(day, data_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(target, index=False)
    return {"file": target.name, "rows": int(len(frame))}

def transform(day: str, data_dir: Path = DATA_DIR) -> dict:
    frame = pd.read_csv(staged_path(day, data_dir), dtype=str, keep_default_na=False)
    numeric = frame[FEATURES].apply(pd.to_numeric, errors="coerce")
    labels = pd.to_numeric(frame["label"], errors="coerce")
    valid = numeric.notna().all(axis=1) & labels.isin(LABELS)
    clean = pd.concat([numeric, labels.rename("label")], axis=1).loc[valid].copy()
    invalid = int((~valid).sum())
    before = len(clean)
    clean = clean.drop_duplicates().reset_index(drop=True)
    duplicates = before - len(clean)
    if clean.empty:
        raise ValueError(f"No valid wine measurements for {day}")
    clean["sample_id"] = clean[FEATURES].round(6).astype(str).agg("|".join, axis=1)
    target = processed_path(day, data_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(target, index=False)
    return {"file": target.name, "rows_in": len(frame), "invalid": invalid,
            "duplicates": duplicates, "rows_out": len(clean)}

def load(day: str, data_dir: Path = DATA_DIR) -> dict:
    frame = pd.read_csv(processed_path(day, data_dir))
    target = warehouse_path(data_dir)
    target.parent.mkdir(parents=True, exist_ok=True)
    columns = ", ".join(f'"{name}" REAL' for name in FEATURES)
    with sqlite3.connect(target) as db:
        db.execute(f"""CREATE TABLE IF NOT EXISTS wine_samples (
            day TEXT NOT NULL, {columns}, label INTEGER NOT NULL,
            sample_id TEXT NOT NULL, PRIMARY KEY(day, sample_id))""")
        db.execute("DELETE FROM wine_samples WHERE day = ?", (day,))
        frame.assign(day=day).to_sql("wine_samples", db, if_exists="append", index=False)
        count = db.execute("SELECT COUNT(*) FROM wine_samples WHERE day = ?", (day,)).fetchone()[0]
        days = db.execute("SELECT COUNT(DISTINCT day) FROM wine_samples").fetchone()[0]
    return {"day": day, "rows": int(count), "unique_days": int(days)}
