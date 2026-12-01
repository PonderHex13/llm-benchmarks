Add Redis to `docker-compose.yml`:

- New service `redis` using image `redis:7-alpine`, with a healthcheck that runs `redis-cli ping`, and a named volume `redis-data` mounted at `/data` (declare the volume at the top level).
- `web` must wait until redis is **healthy** before starting, and still wait for `db` as it does today.
- `web` gets the environment variable `REDIS_URL=redis://redis:6379/0`. Keep its existing variables.
- Do not change the `db` service.
