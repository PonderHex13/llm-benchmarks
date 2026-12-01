from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
subj = git("log", "main", "--format=%s", **O).splitlines()
check(subj == ["Add CSV export", "Initial commit"], f"origin main: one new commit 'Add CSV export' ({subj})")
check(git("rev-parse", "main^{tree}", **O) == (WS / "tree.txt").read_text().strip(), "same final content")
check(git("rev-parse", "main") == git("rev-parse", "main", **O), "local main == origin main")
check(git("status", "--porcelain") == "", "working tree clean")
fsck_ok()
done()
