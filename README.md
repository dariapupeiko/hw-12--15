# MLOps — домашние работы 12–15

Четыре отдельные работы на датасете Wine и нейросети MLP.

| Работа | Тема |
|---|---|
| HW12 | Kubernetes: конфигурация и проверки сервиса |
| HW13 | CI/CD: тесты, линтер и сборка Docker |
| HW14 | Helm: установка и обновление приложения |
| HW15 | Airflow: ETL-процесс и SQLite |

## Стек

- Python, PyTorch, scikit-learn
- uv для окружения и lock-файла
- Ruff, pytest, pytest-cov
- Docker и Docker Compose
- Kubernetes, Helm
- Apache Airflow

## Установка и проверки

```bash
uv sync --locked --group dev
uv run ruff check .
uv run pytest
```

## Структура работ

Каждая работа находится в отдельном каталоге `hw12`–`hw15`.
В проекте используется Wine dataset и MLP-классификатор. Для сервиса
предусмотрены Docker-образ, Kubernetes-манифесты и Helm chart.
Airflow DAG выполняет ETL-загрузку измерений вина в SQLite.

CI запускает проверки качества кода, тесты, сборку контейнера,
проверку Helm-манифестов и интеграционные сценарии Kubernetes/Airflow.
