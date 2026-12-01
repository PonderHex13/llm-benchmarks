Create a new GitHub Actions workflow `.github/workflows/release.yml` for this Node project:

- Runs only when a tag starting with `v` is pushed (e.g. `v1.2.0`) — not on branch pushes.
- Workflow permission: `contents: write` (and nothing broader).
- One job `release` on `ubuntu-latest`:
  1. check out the code (`actions/checkout@v4`)
  2. set up Node 20 with npm caching (`actions/setup-node@v4`)
  3. `npm ci` and `npm run build`
  4. zip the `dist` folder into `app-<tag>.zip` (the tag name, e.g. `app-v1.2.0.zip`)
  5. create a GitHub release for the tag with that zip attached, using the `gh` CLI (`gh release create`), authenticated with the built-in `GITHUB_TOKEN` via the `GH_TOKEN` environment variable.

`actionlint` must report no errors. Look at the existing CI workflow for the project's conventions.
