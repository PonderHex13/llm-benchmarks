The CI workflow `.github/workflows/ci.yml` is broken — `actionlint` reports errors and it never ran properly. Fix it so that:

- `actionlint` reports no errors.
- The `test` job runs on `ubuntu-latest` with a matrix over Python `3.11`, `3.12` and `3.13`, uses `actions/setup-python` with pip caching (`cache: pip`), installs `requirements.txt` and runs `pytest`.
- Use current major versions: `actions/checkout@v4`, `actions/setup-python@v5`.
- The `deploy` job runs only after `test` succeeds and only for pushes to the `main` branch (not for pull requests).
- Keep the existing triggers and the deploy step itself.
