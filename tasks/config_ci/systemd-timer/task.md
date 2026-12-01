We are replacing this cron job (from `crontab.txt`) with a systemd timer:

```
30 2 * * 1-5 /opt/backup/backup.sh >> /var/log/backup.log 2>&1
```

Create `backup.service` and `backup.timer`:
- The service runs `/opt/backup/backup.sh` once per activation (oneshot) as the user `backup`. Output goes to the journal (no shell redirection).
- The timer runs it at the same times as the cron entry, and runs a missed backup after the machine was off (`Persistent`).
- The timer must be enable-able (`[Install]`, `WantedBy=timers.target`).

Both files must pass `systemd-analyze verify`.
