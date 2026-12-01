# Architecture

Traffic enters through the nginx `gateway`, which serves the `web` frontend and proxies `/api/` to the `api` service. The `api` and the background `worker` share PostgreSQL and Redis; the API also stores files in MinIO.

```mermaid
flowchart LR
  gateway[gateway: nginx] --> web
  gateway --> api
  api --> postgres[(postgres)]
  api --> redis
  api --> minio
  worker --> redis
  worker --> postgres
```

## Services

| Service | Image | Ports |
|---|---|---|
| gateway | nginx:1.27 | 443:443, 80:80 |
| web | ghcr.io/acme/web:3.1 | - |
| api | ghcr.io/acme/api:3.1 | - |
| worker | ghcr.io/acme/api:3.1 | - |
| postgres | postgres:16 | 5432:5432 |
| redis | redis:7-alpine | - |
| minio | minio/minio:RELEASE.2026-10-01 | 9001:9001 |
