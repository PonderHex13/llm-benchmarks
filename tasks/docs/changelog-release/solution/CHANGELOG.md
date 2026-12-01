# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.0.0] - 2026-11-30

### Added
- New `/v1/orders/export` endpoint for CSV export of orders.
- Webhook retries with exponential backoff.

### Changed
- **BREAKING**: the deprecated `/v0` endpoints have been removed.

### Fixed
- Rounding error in invoice totals for amounts above 10k.
- Refresh token is now rotated after a password change.

## [1.4.0] - 2026-09-15

### Added
- Customers can download invoices as PDF.

### Fixed
- Order search ignored the date filter.

## [1.3.2] - 2026-08-01

### Fixed
- Crash when an order had no shipping address.

[Unreleased]: https://github.com/acme/shop/compare/v2.0.0...HEAD
[2.0.0]: https://github.com/acme/shop/compare/v1.4.0...v2.0.0
[1.4.0]: https://github.com/acme/shop/compare/v1.3.2...v1.4.0
[1.3.2]: https://github.com/acme/shop/compare/v1.3.1...v1.3.2
