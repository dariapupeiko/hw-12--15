# HW14 — Развёртывание через Helm

Сервис Wine MLP упакован в Helm chart.

В chart описаны Deployment, Service, ConfigMap, ResourceQuota и LimitRange. Secret создаётся отдельно. Параметры сервиса задаются через `values.yaml`.

## Проверка и запуск

```bash
helm lint hw14/helm/wine-api
helm template wine hw14/helm/wine-api -n wine-mlops
kubectl create namespace wine-mlops
kubectl -n wine-mlops create secret generic wine-api-secret --from-literal=api-key='replace-me'
helm upgrade --install wine hw14/helm/wine-api -n wine-mlops
kubectl -n wine-mlops rollout status deployment/wine-wine-api
helm test wine -n wine-mlops
```

## Обновление и откат

```bash
helm upgrade wine hw14/helm/wine-api -n wine-mlops --set config.maxBatch=8
helm history wine -n wine-mlops
helm rollback wine 1 -n wine-mlops
```

CI проверяет chart и выполняет развёртывание в тестовом кластере.
