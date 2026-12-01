Clean up `docker-compose.yml`:

1. **Secrets out of the file:** no secret value may remain in `docker-compose.yml` — that is the database password (used by `db` as `POSTGRES_PASSWORD` and by the app as `DATABASE_PASSWORD`) and `SECRET_KEY`. Reference them as `${...}` variables and put the current values in a new `.env` file. Add `.env` to `.gitignore`.
2. Create `.env.example` with the same keys as `.env` but **empty** values.
3. **No duplication:** `api` and `worker` share the same environment block today. Define it once as a YAML extension field (`x-app-env: &app-env`) and reuse it in both services. Each service must end up with exactly the same variables and values as before.
4. Add `restart: unless-stopped` to every service.

Do not change images, ports, or commands.
