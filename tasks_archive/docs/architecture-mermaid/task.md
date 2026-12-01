Create `ARCHITECTURE.md` describing how the services in this project fit together. Base it only on `deploy/docker-compose.yml` and `deploy/nginx.conf`.

It must contain:
1. A short overview paragraph.
2. A Mermaid diagram (```` ```mermaid ```` block, `flowchart`) with one node per compose service, using the **service name as the node id**, and an arrow `A --> B` for every dependency: when A `depends_on` B, and when nginx in the gateway proxies to B. No other arrows.
3. A `## Services` table with columns Service, Image, Ports — one row per service; Ports shows the published host:container ports or `-` if none.
