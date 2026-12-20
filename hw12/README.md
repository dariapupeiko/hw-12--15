# HW12 — Проверка Kubernetes-конфигурации

Реализован отдельный сервис классификации вина на датасете **Wine** из scikit-learn. Модель — полносвязная нейросеть MLPClassifier (32, 16) со StandardScaler; это другой набор данных и другой тип модели по сравнению с проектом классификации изображений.

## Что входит
- Namespace, Deployment, Service, ConfigMap, Secret, PVC, ResourceQuota и LimitRange.
- API-ключ монтируется файлом, не передаётся через переменную окружения.
- Проверка /health, авторизации, ограничения размера batch, перезапуска pod и сохранности PVC.
- Отдельный скрипт запуска проверок с JSON-отчётом.

## Запуск
```bash
uv sync --group dev
uv run python -m wine_mlops.model
docker build -f docker/serve.Dockerfile -t wine-mlops-api:local .
kubectl apply -k hw12/k8s
kubectl -n wine-mlops create secret generic wine-api-secret --from-literal=api-key='replace-me'
kubectl -n wine-mlops rollout status deployment/wine-api
uv run python -m wine_mlops.k8s_check
```

Проверки кластера требуют работающего Kubernetes-кластера, kubectl и собранного локального образа. Без этих компонентов нельзя считать runtime-проверки пройденными.
