from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
check(git("log", "-1", "--format=%s", "main", **O) == "Fix typo in README", "pushed commit 'Fix typo in README'")
check(git("log", "main", "--format=%s", **O).splitlines()[1:] == ["Add description", "Initial commit"], "published history kept")
check(git("diff", "--name-only", "main~1", "main", **O) == "README.md", "commit changes only README.md")
check("small app" in git("show", "main:README.md", **O), "typo fixed on origin")
check("TODO: finish" in (WS / "repo/app.py").read_text(), "app.py work still in working tree")
check(git("status", "--porcelain").strip() == "M app.py", f"only app.py uncommitted ({git('status', '--porcelain')!r})")
done()
