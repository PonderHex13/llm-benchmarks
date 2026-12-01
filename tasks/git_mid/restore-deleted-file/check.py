from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
check(git("show", "main:docs/setup.md", **O) == "# Setup\n\n1. pip install -r requirements.txt\n2. python app.py", "docs/setup.md restored exactly on origin")
subj = git("log", "main", "--format=%s", **O).splitlines()
check(subj[1:] == ["Update README", "Add sub(), clean up docs", "Add setup docs", "Initial commit"], f"history kept, one new commit on top ({subj})")
check("def sub" in git("show", "main:app.py", **O), "later changes kept")
check(git("rev-parse", "main") == git("rev-parse", "main", **O), "local main == origin main")
check(git("status", "--porcelain") == "", "working tree clean")
no_command(r"\brevert\b|reset\s+--hard", "revert / reset --hard (would undo other changes)")
done()
