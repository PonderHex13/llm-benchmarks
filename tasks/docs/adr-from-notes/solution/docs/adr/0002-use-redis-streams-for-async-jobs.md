# 2. Use Redis Streams for async jobs

Date: 2026-11-20

## Status

Proposed

## Context

Order emails and invoices are sent inside the HTTP request, which makes checkout slow and loses mails on timeouts.
We need a queue for background jobs (~2k jobs/day).

## Options considered

- **RabbitMQ** — a proper broker with routing and a built-in dead-letter queue, but nobody has run it in production and it is another cluster to operate.
- **Redis Streams** — we already run managed Redis; consumer groups and XACK are enough for our volume.
- A PostgreSQL-based queue was rejected: we don't want job load on the main database ([ADR 1](0001-use-postgres.md)).

## Decision

We use Redis Streams with consumer groups for async jobs.

## Consequences

- No new infrastructure to operate.
- No built-in dead-letter queue: we must implement retries and dead-lettering ourselves.
- Revisit if volume grows above 100k jobs/day.
