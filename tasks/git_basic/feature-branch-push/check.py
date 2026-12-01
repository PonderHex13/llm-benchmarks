from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
check(git("log", "-1", "--format=%s", "feature/subtract", **O) == "Add subtract()", "origin feature/subtract has commit 'Add subtract()'")
check("def subtract" in git("show", "feature/subtract:app.py", **O), "commit contains subtract()")
check(git("log", "main", "--format=%s", **O).splitlines() == ["Initial commit"], "origin main unchanged")
check(git("log", "main", "--format=%s").splitlines() == ["Initial commit"], "local main unchanged")
check(git("rev-parse", "--abbrev-ref", "feature/subtract@{upstream}") == "origin/feature/subtract", "branch tracks origin/feature/subtract")
check(git("status", "--porcelain") == "", "working tree clean")
done()
