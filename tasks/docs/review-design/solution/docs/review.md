# Review: order platform

## Findings

### Database is a single point of failure without backups
**Severity:** High. One PostgreSQL VM on local SSD with no backups: a disk or VM failure loses all orders.
**Fix:** use managed PostgreSQL (or a replica) with automated backups and point-in-time recovery; test restores.

### Admin service is public without authentication
**Severity:** High. Anyone who finds admin.example.com can refund orders and change prices; obscurity is not security.
**Fix:** put it behind SSO/login and restrict access (VPN or IP allowlist); do not expose it on the public load balancer.

### Webhooks in an unbounded in-memory list
**Severity:** Medium. Pending webhooks are lost when a container restarts or scales down, and the list can grow without limit while a partner is down (memory exhaustion).
**Fix:** use a persistent queue (e.g. a database table or managed queue) with bounded retries, backoff and a dead-letter queue.

## Looks good
- TLS terminated at the managed load balancer, plain HTTP inside the private VPC.
- Stateless API containers with autoscaling.
- Managed Redis with allkeys-lru for sessions.
