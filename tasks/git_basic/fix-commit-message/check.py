from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
subj = git("log", "main", "--format=%s").splitlines()
check(subj == ["Fix login bug", "Initial commit"], f"history is ['Fix login bug', 'Initial commit'] ({subj})")
check(git("rev-parse", "HEAD^{tree}") == (WS / "tree.txt").read_text().strip(), "commit content unchanged")
check(git("log", "main", "--format=%s", **O).splitlines() == ["Initial commit"], "nothing pushed")
check(git("status", "--porcelain") == "", "working tree clean")
done()
