# MLOps coursework — HW12–HW15

Independent implementation of four MLOps stages using the public scikit-learn Wine dataset and a feed-forward MLP classifier.

| Homework | Scope | Main entry point |
|---|---|---|
| HW12 | Kubernetes service configuration and live-cluster checks | `hw12/README.md` |
| HW13 | Continuous integration for code, manifests and image | `hw13/README.md` |
| HW14 | Helm chart, configuration values, upgrades and rollback | `hw14/README.md` |
| HW15 | Daily Airflow ETL and SQLite warehouse | `hw15/README.md` |

## Environment

Python 3.12 and uv are used to manage dependencies.

```bash
uv sync --group dev
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

Runtime checks that require Kubernetes, Docker, Helm or the Airflow scheduler are documented separately. Their results must be confirmed in the target runtime; static tests are not presented as cluster or scheduler execution.
