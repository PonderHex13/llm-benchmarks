# Settings format

`settings.yaml` has one top-level mapping per INI section, using the section name in lowercase.
Nested sections (`[server.tls]`) become nested mappings (`server: {tls: {...}}`).

Type rules:
- whole numbers → integers, decimals → floats
- `yes`/`no`/`true`/`false` → booleans
- comma-separated values → lists (trim spaces around items)
- everything else → strings (keep version-like values such as `1.20` and zip codes like `01234` as **strings**)
- keys stay exactly as they are in the INI file
