# Order platform — architecture proposal

## Components
- **Load balancer** (managed, HTTPS only). TLS is terminated at the load balancer; traffic inside the private VPC is plain HTTP.
- **API service**: 3 stateless containers behind the load balancer, autoscaling 3–10.
- **Webhook dispatcher**: inside each API container, outgoing webhooks to partners are put in an in-process Python list and sent by a background thread. If a partner is down we keep retrying; the list has no size limit.
- **Admin service**: internal tool to refund orders and edit prices. Exposed at `https://admin.example.com` through the same public load balancer. No login screen — it is an internal tool and only staff know the URL.
- **Database**: one PostgreSQL 16 VM (8 vCPU, 32 GB) used by API and admin. Data disk is local SSD for speed. Backups: not set up yet, will add later.
- **Cache**: managed Redis for sessions, 1 GB, eviction policy `allkeys-lru`.

## Data flow
Client → load balancer → API → PostgreSQL. API → webhook list → partners. Staff → admin.example.com → admin service → PostgreSQL.

## Expected load
~50 requests/s peak, ~20k webhooks/day.
