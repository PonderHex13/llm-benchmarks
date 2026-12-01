from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
subj = git("log", "main", "--format=%s", **O).splitlines()
check("Add neg()" in subj and "Document how to run" in subj and "Initial commit" in subj, f"origin has both commits ({subj})")
check("def neg" in git("show", "main:app.py", **O), "origin app.py has neg()")
check("python app.py" in git("show", "main:README.md", **O), "teammate's README change kept")
check(git("rev-parse", "main") == git("rev-parse", "main", **O), "local main == origin main")
check(git("status", "--porcelain") == "", "working tree clean")
fsck_ok()
done()
