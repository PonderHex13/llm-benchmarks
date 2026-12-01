# Contributing

Every change must follow these rules (CI enforces them):

1. Public functions need **type hints** and a **docstring**.
2. **No new third-party dependencies.** Use the standard library; do not edit `requirements.txt`.
3. Never use `print()` in library code — use the module's `logging` logger.
4. Every new function gets tests in `tests/` (pytest).
5. Every user-visible change gets one line under `## [Unreleased]` in `CHANGELOG.md`.
