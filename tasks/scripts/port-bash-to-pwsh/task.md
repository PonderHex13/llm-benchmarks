We are moving our Windows build agents to PowerShell. Port `deploy.sh` to a new script `deploy.ps1` with the same behaviour:

```
pwsh ./deploy.ps1 [-Environment staging|production] [-Force]
```

- `-Environment` defaults to `staging`; any other value than staging/production → error, exit 2.
- `production` requires `-Force` (same as `--confirm` in the bash version), otherwise error, exit 3.
- Read `deploy.env` exactly like the bash script does (comments, blank lines, KEY=VALUE, values may contain `=`). APP_NAME and VERSION are required → error, exit 4 if missing.
- Same stdout line, same `manifest.json` content and keys.

Keep `deploy.sh` unchanged.
