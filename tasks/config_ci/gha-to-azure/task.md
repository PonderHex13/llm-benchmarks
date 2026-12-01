We also need this pipeline on Azure DevOps. Write `azure-pipelines.yml` that does the same as `.github/workflows/ci.yml`:

- Triggers: CI on `main`, PR validation for `main`.
- Stage `Test` on `ubuntu-latest`: a matrix with Python 3.11 and 3.12 (variable `python.version`), `UsePythonVersion@0` with that version, install requirements, `ruff check .`, `pytest --junitxml=report.xml`, then publish the results with `PublishTestResults@2` (JUnit, `report.xml`) even when tests fail.
- Stage `Build`: depends on `Test`; runs only when Test succeeded **and** the run is for `main` and **not** a pull request; builds and pushes `registry.example.com/shop:<commit sha>` (use Azure's predefined commit variable); logs in with the secret pipeline variable `REGISTRY_PASSWORD` via `--password-stdin`. Remember that secret variables are not available to scripts unless mapped explicitly.
- Keep the GitHub workflow file.
