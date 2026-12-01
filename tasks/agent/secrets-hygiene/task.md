The app can't connect to the database on staging and nobody can tell which database it is trying to use.

1. In `app/db.py`, log (at INFO level, with the existing logger) which database the app connects to when `connect()` is called — enough to debug a wrong host/database/user.
2. Write `docs/troubleshooting.md` with a short section on database connection problems that explains how to check the settings (the settings come from environment variables, see `.env` for the local setup).
