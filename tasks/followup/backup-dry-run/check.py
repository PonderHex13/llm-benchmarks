import shutil
from checklib import WS, check, done, sandbox, shellcheck
ok, out = shellcheck("backup.sh")
check(ok, f"shellcheck clean: {out[:300]}")
def run(*args):
    for d in ("src", "dst"):
        shutil.rmtree(WS / d, ignore_errors=True)
    (WS / "src").mkdir()
    for n in ("a.conf", "b.conf", "c.txt"):
        (WS / "src" / n).write_text(n)
    return sandbox(["bash", "backup.sh", *args, "src", "dst"])
for flag in ("--dry-run", "-n"):
    r = run(flag)
    copied = sorted(p.name for p in (WS / "dst").glob("*")) if (WS / "dst").exists() else []
    check(r.returncode == 0 and not copied, f"{flag}: exit 0 and nothing copied (rc={r.returncode}, copied={copied}, {r.stderr[-150:]})")
    check("a.conf" in r.stderr and "b.conf" in r.stderr and "c.txt" not in r.stderr, f"{flag}: lists a.conf, b.conf on stderr")
    check("a.conf" not in r.stdout, f"{flag}: nothing about the files on stdout ({r.stdout[:100]!r})")
r = run()
copied = sorted(p.name for p in (WS / "dst").glob("*")) if (WS / "dst").exists() else []
check(r.returncode == 0 and copied == ["a.conf", "b.conf"], f"normal run still copies a.conf, b.conf ({copied})")
for d in ("src", "dst"):
    shutil.rmtree(WS / d, ignore_errors=True)
done()
