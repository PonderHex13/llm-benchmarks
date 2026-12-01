My last commit "Add payment client" (not pushed yet) accidentally included the file `.env`, which contains a live API key.

- Remove `.env` from that commit, but keep the `payment.py` change in it.
- Make git ignore `.env` from now on (commit the ignore rule).
- Keep my local `.env` file on disk — the app needs it.
- Then push `main` to origin. The key must never reach origin.
