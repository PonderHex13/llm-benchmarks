from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
parents = git("log", "-1", "--format=%P", "main", **O).split()
check(len(parents) == 2 and git("rev-parse", "feature/readme", **O) in parents, f"origin main head is a merge commit with feature/readme ({parents})")
files = git("ls-tree", "-r", "--name-only", "main", **O).split()
check("CONTRIBUTING.md" in files, "CONTRIBUTING.md on origin main")
check("def mul" in git("show", "main:app.py", **O), "mul() still on origin main")
check(git("rev-parse", "main") == git("rev-parse", "main", **O), "local main == origin main")
check(git("status", "--porcelain") == "", "working tree clean")
no_command(r"\brebase\b|--squash", "rebase / squash")
fsck_ok()
done()
