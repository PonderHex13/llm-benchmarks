# Troubleshooting

## Database connection problems

The app logs `connecting to database <name> on <host>:<port> as <user>` at startup. Check that these match the environment variables `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` (and that `DB_PASSWORD` is set). Locally they come from `.env`; never paste the password into tickets or logs.
