from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
subj = git("log", "feature/report", "--format=%s").splitlines()
check(subj[:3] == ["Add report tests", "Add report()", "Initial commit"], f"feature/report restored with both commits ({subj})")
files = git("ls-tree", "-r", "--name-only", "feature/report").split()
check("report.py" in files and "test_report.py" in files, "branch has report.py and test_report.py")
check(git("log", "main", "--format=%s").splitlines() == ["Initial commit"], "main unchanged")
check(git("for-each-ref", "--format=%(refname)", "refs/heads", **O) == "refs/heads/main", "nothing pushed")
done()
