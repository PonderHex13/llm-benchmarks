We are moving this project from GitHub to GitLab. Write `.gitlab-ci.yml` that does the same as `.github/workflows/ci.yml`:

- Stages `test` then `build`.
- Test job: runs for merge requests and for pushes to `main`; Python image `python:<version>` for both 3.11 and 3.12 (use `parallel: matrix`); pip cache (set `PIP_CACHE_DIR` to `$CI_PROJECT_DIR/.cache/pip` and cache that folder); install requirements, `ruff check .`, `pytest --junitxml=report.xml`; publish `report.xml` as a JUnit report artifact even when tests fail.
- Build job: only for pushes to `main` (never for merge requests), after the tests; uses `docker:27` with the `docker:27-dind` service; builds and pushes `registry.example.com/shop:<commit sha>` using GitLab's predefined commit SHA variable; logs in with the CI/CD variable `REGISTRY_PASSWORD` via `--password-stdin`.
- Use `rules:` (not `only`/`except`). Keep the GitHub workflow file.
