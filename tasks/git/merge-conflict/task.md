Merge the branch `feature/port` into `main`. There will be a conflict in `config.py`.

Resolve it keeping **both** sides: main's changes (`TIMEOUT = 30`, `RETRIES = 3`) and the feature's changes (`PORT = 9000`, `HOST = "0.0.0.0"`). We want a real merge commit (no rebase, no squash). Then push `main` to origin.
