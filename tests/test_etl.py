from pathlib import Path
import shutil
import pandas as pd
import pytest
from wine_mlops import etl

def fixture_data(tmp_path):
    day = "20261220"
    raw = etl.raw_path(day, tmp_path)
    raw.parent.mkdir(parents=True)
    shutil.copyfile(Path(__file__).resolve().parents[1] / "hw15/examples/wine_measurements.csv", raw)
    return day

def test_etl_filters_invalid_and_duplicate_rows(tmp_path):
    day = fixture_data(tmp_path)
    assert etl.extract(day, tmp_path)["rows"] == 6
    result = etl.transform(day, tmp_path)
    assert result == {"file": f"{day}.csv", "rows_in": 6, "invalid": 2, "duplicates": 1, "rows_out": 3}
    frame = pd.read_csv(etl.processed_path(day, tmp_path))
    assert len(frame) == 3
    assert frame["label"].isin([0, 1, 2]).all()
    assert frame["sample_id"].is_unique

def test_load_is_idempotent(tmp_path):
    day = fixture_data(tmp_path)
    etl.extract(day, tmp_path)
    etl.transform(day, tmp_path)
    assert etl.load(day, tmp_path)["rows"] == 3
    assert etl.load(day, tmp_path)["rows"] == 3

def test_transform_rejects_empty_partition(tmp_path):
    day = "20261221"
    staged = etl.staged_path(day, tmp_path)
    staged.parent.mkdir(parents=True)
    staged.write_text(",".join(etl.FEATURES + ["label"]) + "\n")
    with pytest.raises(ValueError):
        etl.transform(day, tmp_path)
