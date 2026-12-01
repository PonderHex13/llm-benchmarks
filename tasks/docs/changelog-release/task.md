Prepare the release notes. `commits.txt` lists the commits since the last release (Conventional Commits format).

Update `CHANGELOG.md` (Keep a Changelog format):

- Pick the next version number according to Semantic Versioning based on these commits.
- Add a section for it dated `2026-11-30`, directly below an empty `## [Unreleased]` section.
- Group entries under `### Added` (feat), `### Fixed` (fix) and `### Changed` (breaking changes — mark them with **BREAKING**). Leave out chore/docs/ci/test commits.
- Write entries for humans (no commit hashes, no `feat:` prefixes).
- Update the compare links at the bottom of the file.
- Do not modify the existing release sections.
