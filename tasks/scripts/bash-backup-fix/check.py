import os, shutil, tarfile, time
from checklib import WS, check, done, sandbox, shellcheck

ok, out = shellcheck("backup.sh")
check(ok, "shellcheck clean" + ("" if ok else f": {out[:400]}"))

t = WS / "_t"
shutil.rmtree(t, ignore_errors=True)
(t / "src dir").mkdir(parents=True)
(t / "src dir" / "a file.txt").write_text("hello")
(t / "sub").mkdir()
S = str(WS / "backup.sh")

# 1. spaces
r = sandbox(["bash", S, "src dir", "out dir"], cwd=t)
tars = list((t / "out dir").glob("backup-*.tar.gz"))
check(r.returncode == 0 and len(tars) == 1, f"backup with spaces works (rc={r.returncode}, {len(tars)} archives) {r.stderr[:200]}")
if tars:
    names = tarfile.open(tars[0]).getnames()
    check(any(n.endswith("a file.txt") for n in names), "archive contains the source files")

# 2. missing source
r = sandbox(["bash", S, "nope", "out2"], cwd=t)
check(r.returncode == 1, f"missing source exits 1 (got {r.returncode})")
check(r.stderr.strip() != "", "missing source prints error to stderr")
check(not (t / "out2").exists(), "missing source does not create DEST_DIR")

# 3. relative dest from another cwd
r = sandbox(["bash", S, "../src dir", "rel out"], cwd=t / "sub")
check(len(list((t / "sub" / "rel out").glob("backup-*.tar.gz"))) == 1, "relative DEST_DIR resolved from caller's cwd")

# 4. KEEP
k = t / "keep"
k.mkdir()
for i in range(4):
    f = k / f"backup-2020010{i+1}-000000.tar.gz"
    f.write_text("old")
    old = time.time() - 86400 * (10 - i)
    os.utime(f, (old, old))
r = sandbox(["bash", S, "src dir", "keep"], cwd=t, env={"KEEP": "2"})
left = sorted(p.name for p in k.glob("backup-*.tar.gz"))
check(len(left) == 2 and "backup-20200104-000000.tar.gz" in left and any(not n.startswith("backup-2020") for n in left),
      f"KEEP=2 keeps the 2 newest (left: {left})")

# 5. usage
r = sandbox(["bash", S], cwd=t)
check(r.returncode == 2 and r.stderr.strip() != "", f"no args -> usage on stderr, exit 2 (got {r.returncode})")
shutil.rmtree(t, ignore_errors=True)
done()
