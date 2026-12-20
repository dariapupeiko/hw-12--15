# HW13 — CI/CD

GitHub Actions автоматически проверяет pull request и изменения в `main` / `develop`.

## Jobs
1. **quality** — установка зависимостей через uv, Ruff lint/format и pytest с coverage threshold.
2. **manifests** — синтаксическая проверка Kubernetes YAML и `helm lint`.
3. **container** — сборка Docker-образа сервиса.

Workflow использует read-only token, ограничивает параллельные запуски одной ветки и отменяет устаревшие проверки.

## Локальный запуск
```bash
uv sync --group dev
uv run ruff check .
uv run ruff format --check .
uv run pytest --cov=src/wine_mlops --cov-report=term-missing
docker build -f docker/serve.Dockerfile -t wine-mlops-api:local .
helm lint hw14/helm/wine-api
```

GitHub Actions — единственный источник подтверждения результата удалённого CI. До запуска workflow на GitHub его статус нельзя обозначать как passed.
