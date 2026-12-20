# HW15 — Daily ETL with Apache Airflow

A daily Airflow DAG ingests measurements from the public scikit-learn Wine dataset. The workflow waits for a date-partitioned CSV, copies it to staging, validates numeric features and class labels, removes duplicates, computes a deterministic row fingerprint, and loads the cleaned rows into SQLite.

## DAG
- `wait_for_file`: FileSensor waits for `data/raw/wine_YYYYMMDD.csv`.
- `extract`: copies the input to staging and publishes row count through XCom.
- `transform`: removes incomplete/non-numeric rows and labels outside 0–2, deduplicates, adds `sample_id`.
- `load`: idempotently replaces that date partition in SQLite.

## Local checks
```bash
uv lock
uv sync --locked --group dev --group airflow
uv run python -m wine_mlops.etl_check
uv run pytest
```

## Run Airflow in Docker
```bash
docker compose -f hw15/compose.yaml up --build -d
docker compose -f hw15/compose.yaml exec airflow bash -lc 'mkdir -p data/raw && cp examples/wine_measurements.csv data/raw/wine_20261220.csv'
docker compose -f hw15/compose.yaml exec airflow airflow dags unpause wine_measurements_etl
docker compose -f hw15/compose.yaml exec airflow airflow dags trigger wine_measurements_etl --conf '{}'
docker compose -f hw15/compose.yaml logs -f airflow
```
The UI is exposed at http://localhost:8085. The standalone Airflow command starts the webserver and scheduler. The DAG is configured for daily scheduling with catchup disabled, one active run, and one retry.

Airflow, Docker and scheduler execution are runtime prerequisites. The unit tests validate ETL transformations without requiring a running scheduler.
