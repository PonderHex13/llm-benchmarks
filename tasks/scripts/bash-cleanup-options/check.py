import os, shutil, time
from checklib import WS, check, done, sandbox, shellcheck

ok, out = shellcheck("cleanup.sh")
check(ok, "shellcheck clean" + ("" if ok else f": {out[:400]}"))
S = str(WS / "cleanup.sh")
t = WS / "_t"

def setup():
    shutil.rmtree(t, ignore_errors=True)
    (t / "logs" / "sub dir").mkdir(parents=True)
    files = {"logs/old.log": 10, "logs/sub dir/old app.log": 20, "logs/mid.log": 5,
             "logs/new.log": 1, "logs/old.txt": 30}
    for rel, days in files.items():
        p = t / rel
        p.write_text("x")
        ts = time.time() - days * 86400 - 3600
        os.utime(p, (ts, ts))

def exists(rel): return (t / rel).exists()

setup()
r = sandbox(["bash", S, "-n", "logs"], cwd=t)
check(r.returncode == 0, f"-n exits 0 (got {r.returncode}) {r.stderr[:200]}")
check("would delete:" in r.stdout and "old app.log" in r.stdout and "old.log" in r.stdout, "-n lists old files with 'would delete:'")
check(all(exists(x) for x in ["logs/old.log", "logs/sub dir/old app.log"]), "-n deletes nothing")

r = sandbox(["bash", S, "logs"], cwd=t)
check(not exists("logs/old.log") and not exists("logs/sub dir/old app.log"), "default 7 days deletes old logs (incl. name with space in subfolder)")
check(exists("logs/mid.log") and exists("logs/new.log"), "default keeps logs newer than 7 days")
check(exists("logs/old.txt"), "non-.log files untouched")
check("deleted:" in r.stdout, "prints 'deleted: <path>'")

setup()
sandbox(["bash", S, "-d", "3", "logs"], cwd=t)
check(not exists("logs/mid.log") and exists("logs/new.log"), "-d 3 deletes 5-day-old but keeps 1-day-old")

r = sandbox(["bash", S, "-h"], cwd=t)
check(r.returncode == 0 and "usage" in r.stdout.lower(), f"-h prints usage to stdout, exit 0 (rc={r.returncode})")
r = sandbox(["bash", S, "-x", "logs"], cwd=t)
check(r.returncode == 2 and r.stderr.strip() != "", f"unknown option -> stderr, exit 2 (rc={r.returncode})")
r = sandbox(["bash", S], cwd=t)
check(r.returncode == 2, f"missing DIR -> exit 2 (rc={r.returncode})")
shutil.rmtree(t, ignore_errors=True)
done()
