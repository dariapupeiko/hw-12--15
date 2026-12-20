# HW15 — ETL в Apache Airflow

DAG ежедневно загружает CSV с измерениями Wine, проверяет данные, удаляет дубликаты и сохраняет результат в SQLite.

## Этапы DAG
- `wait_for_file` — ожидание файла за нужную дату.
- `extract` — копирование данных во временную область.
- `transform` — проверка типов, меток классов и удаление дублей.
- `load` — идемпотентная загрузка в SQLite.

## Запуск

```bash
uv sync --group dev --group airflow
uv run python -m wine_mlops.etl_check
uv run pytest

docker compose -f hw15/compose.yaml up --build -d
```

Airflow UI: http://localhost:8085

Для проверки DAG:

```bash
docker compose -f hw15/compose.yaml exec airflow airflow dags test wine_measurements_etl 2026-12-20
```
