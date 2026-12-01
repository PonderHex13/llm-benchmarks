from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
src = git("show", "main:stats.py", **O)
ns = {}
try:
    exec(src, ns)
    check(ns["average"]([]) == 0 and ns["average"]([2, 4]) == 3, "origin main: average([]) == 0 (fix applied)")
except Exception as e:
    check(False, f"origin main stats.py works: {e}")
check("median" not in src, "median() (other feature commit) not on main")
check("STATS.md" not in git("ls-tree", "-r", "--name-only", "main", **O).split(), "STATS.md not on main")
subj = git("log", "main", "--format=%s", **O).splitlines()
check(subj[0] == "Fix crash on empty list" and "Add stats module" in subj, f"main has the fix commit on top ({subj})")
check(git("rev-list", "--merges", "main", **O) == "", "no merge commit on main")
check(git("log", "feature/stats", "--format=%s", **O).splitlines()[:3] == ["Document stats", "Fix crash on empty list", "Add median()"], "feature/stats unchanged")
check(git("rev-parse", "main") == git("rev-parse", "main", **O), "local main == origin main")
fsck_ok()
done()
