# HW14 — Helm chart

The Wine MLP inference service is packaged as a Helm chart. The chart manages the Deployment, Service, ConfigMap, ResourceQuota and LimitRange. The API key Secret is intentionally provisioned outside Helm so an uninstall or rollback does not delete credentials.

## Chart contents
- `Chart.yaml`, `values.yaml`, `values.schema.json`
- templates for config, quota/defaults, Deployment, Service and a Helm test Pod
- ConfigMap checksum annotation triggers a rolling update when settings change
- init container copies the model artifact from the immutable application image into a pod-local `emptyDir` volume; no external storage provisioner is required

## Validate and install
```bash
helm lint hw14/helm/wine-api
helm template wine hw14/helm/wine-api -n wine-mlops
kubectl create namespace wine-mlops
kubectl -n wine-mlops create secret generic wine-api-secret --from-literal=api-key='replace-me'
helm upgrade --install wine hw14/helm/wine-api -n wine-mlops
kubectl -n wine-mlops rollout status deployment/wine-api
helm test wine -n wine-mlops
```

## Upgrade and rollback
```bash
helm upgrade wine hw14/helm/wine-api -n wine-mlops --set config.maxBatch=8
helm history wine -n wine-mlops
helm rollback wine 1 -n wine-mlops
```

The cluster, image availability and Secret are prerequisites for runtime deployment. `helm lint` and `helm template` can be run without a cluster.
