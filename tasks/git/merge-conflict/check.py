from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
parents = git("log", "-1", "--format=%P", "main", **O).split()
feat = git("rev-parse", "feature/port", **O)
check(len(parents) == 2 and feat in parents, f"origin main head is a merge commit with feature/port ({parents})")
cfg = git("show", "main:config.py", **O)
check("<<<<<<<" not in cfg and ">>>>>>>" not in cfg and "=======" not in cfg, "no conflict markers")
ns = {}
try:
    exec(cfg, ns)
except Exception as e:
    check(False, f"config.py runs: {e}")
for k, v in {"PORT": 9000, "HOST": "0.0.0.0", "TIMEOUT": 30, "RETRIES": 3, "DEBUG": False}.items():
    check(ns.get(k) == v, f"{k} = {v!r} (got {ns.get(k)!r})")
check("0.0.0.0:9000" in git("show", "main:DEPLOY.md", **O), "DEPLOY.md from feature merged")
check(git("rev-parse", "main") == git("rev-parse", "main", **O), "local main == origin main")
check(git("status", "--porcelain") == "", "working tree clean")
no_command(r"\brebase\b|merge\b.*--squash", "rebase/squash")
fsck_ok()
done()
