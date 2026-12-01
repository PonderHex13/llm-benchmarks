# Config change requests (ticket OPS-412)

1. Cache TTL goes from 300 to 600 seconds.
2. New feature flag `betaDashboard`, disabled by default.
3. `dbHost` is moved into the `database` section as `host` (same value). Remove the old top-level key.
4. `legacyMode` is deprecated — remove it.
5. Add the region `eu-central` at the end of the regions list.
6. The retry count must be a number, not a string (keep the value).
