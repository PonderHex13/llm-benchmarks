Our `Dockerfile` works but is slow to build, large, and insecure. Rewrite it:

1. Pin the base image to `python:3.12-slim` (no `latest`).
2. Use a **multi-stage** build: install the Python dependencies in a builder stage, copy only what is needed into the final stage.
3. Better layer caching: copy `requirements.txt` and install dependencies **before** copying the rest of the source. Use `pip install --no-cache-dir`.
4. No secrets in the image: the API key is provided at runtime, so remove it from the Dockerfile.
5. Run as a non-root user.
6. `curl` is needed for a `HEALTHCHECK` that calls `http://localhost:8000/healthz`. Install it in one `RUN` with `apt-get update`, `--no-install-recommends`, and clean up `/var/lib/apt/lists`.
7. `CMD` in exec (JSON array) form. Keep `EXPOSE 8000`.
8. Add a `.dockerignore` that keeps at least `.git`, `.env` and `__pycache__` out of the build context.
