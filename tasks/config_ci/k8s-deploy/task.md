We are moving the `api` service from docker-compose to Kubernetes. `docker-compose.yml` shows how it runs today. `k8s/deployment.yaml` is a first draft that does not work.

1. Fix `k8s/deployment.yaml` so it is valid and consistent (labels/selector, container port 8000, image from compose).
2. Add a `readinessProbe` and a `livenessProbe` (HTTP GET `/healthz` on port 8000) and resource requests/limits (requests: cpu `100m`, memory `128Mi`; limits: cpu `500m`, memory `256Mi`).
3. Create `k8s/configmap.yaml` (ConfigMap `api-config`) with the non-secret settings `LOG_LEVEL` and `API_URL`, and load them into the container from that ConfigMap.
4. `DB_PASSWORD` must come from the existing Secret `api-secrets` (key `db-password`). The password must **not** appear anywhere under `k8s/`.
5. Create `k8s/service.yaml`: a ClusterIP Service `api` exposing port 80 to the container's port 8000.
