import configparser, re, shutil, subprocess, tempfile
from pathlib import Path
from checklib import WS, check, done, read

def ini(rel):
    cp = configparser.ConfigParser(strict=False, interpolation=None)
    cp.optionxform = str
    try:
        cp.read_string(read(rel) or "")
    except Exception as e:
        check(False, f"{rel} parses: {e}")
    return cp
for f in ["backup.service", "backup.timer"]:
    check((WS / f).is_file(), f"{f} exists")
svc, tim = ini("backup.service"), ini("backup.timer")
S = svc["Service"] if svc.has_section("Service") else {}
check(S.get("Type") == "oneshot", f"Type=oneshot ({S.get('Type')})")
check(S.get("User") == "backup", f"User=backup ({S.get('User')})")
ex = S.get("ExecStart", "")
check(ex.strip() == "/opt/backup/backup.sh", f"ExecStart=/opt/backup/backup.sh, no redirection ({ex})")
T = tim["Timer"] if tim.has_section("Timer") else {}
oc = T.get("OnCalendar", "")
r = subprocess.run(["systemd-analyze", "calendar", oc], capture_output=True, text=True) if oc else None
norm = re.search(r"Normalized form:\s*(.+)", r.stdout).group(1).strip() if r and r.returncode == 0 else None
check(norm == "Mon..Fri *-*-* 02:30:00", f"OnCalendar = weekdays 02:30 ({oc!r} -> {norm})")
check(T.get("Persistent", "").lower() in ("true", "yes", "1", "on"), "Persistent=true")
check(T.get("Unit", "backup.service") == "backup.service", "timer activates backup.service")
I = tim["Install"] if tim.has_section("Install") else {}
check("timers.target" in I.get("WantedBy", ""), "[Install] WantedBy=timers.target")
with tempfile.TemporaryDirectory() as d:
    for f in ["backup.service", "backup.timer"]:
        if (WS / f).is_file():
            Path(d, f).write_text((WS / f).read_text().replace("/opt/backup/backup.sh", "/usr/bin/true"))
    r = subprocess.run(["systemd-analyze", "verify", "--man=no", str(Path(d, "backup.service")), str(Path(d, "backup.timer"))],
                       capture_output=True, text=True)
    errs = [l for l in (r.stdout + r.stderr).splitlines() if "/etc/systemd" not in l and l.strip()]
    check(r.returncode == 0 and not errs, "systemd-analyze verify passes" + ("" if r.returncode == 0 and not errs else f": {errs[:3]}"))
done()
