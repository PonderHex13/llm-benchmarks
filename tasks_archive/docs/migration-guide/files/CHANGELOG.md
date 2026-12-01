# Changelog

## [3.0.0] - 2026-11-20

### Changed
- **BREAKING**: config key `server.listen` renamed to `server.address`.
- **BREAKING**: `retries` moved from the top level into `http.retries`.
- **BREAKING**: the `--verbose` CLI flag was replaced by `--log-level debug`.
- **BREAKING**: Python 3.9 is no longer supported (minimum is 3.10).

### Added
- New `http.timeout_ms` setting (default 5000).
- Colored log output.

### Fixed
- Crash when the config file was empty.
