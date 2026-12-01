# 1. Use PostgreSQL as the main database

Date: 2026-10-02

## Status

Accepted

## Context

The order service needs transactions across several tables and ad-hoc reporting queries.
The team already runs PostgreSQL for two other services.

## Options considered

- **PostgreSQL** — mature, transactions, the team knows it.
- **MongoDB** — flexible schema, but multi-document transactions are awkward for us.

## Decision

We use PostgreSQL 16 for all order data.

## Consequences

- Schema changes need migrations (we use Alembic).
- Reporting can query the database directly.
- One more stateful service to back up.
