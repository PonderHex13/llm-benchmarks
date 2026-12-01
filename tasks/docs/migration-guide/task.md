Version 3.0 of our tool has breaking changes. Write `MIGRATION.md` titled "Upgrading from 2.x to 3.0" for users.

Use `CHANGELOG.md` (section 3.0.0) and compare `examples/config.v2.yaml` with `examples/config.v3.yaml`.

- One `##` section per breaking change.
- For config changes, show **before** and **after** YAML snippets (fenced `yaml` blocks; they must be valid YAML).
- End with a `## Checklist` section: a Markdown task list (`- [ ]`) with one item per breaking change.
- Do not list non-breaking changes as breaking.
