from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
files = git("ls-tree", "-r", "--name-only", "main", **O).split()
check("config.local.json" not in files, "config.local.json no longer tracked on origin main")
check(".gitignore" in files and "config.local.json" in git("show", "main:.gitignore", **O), ".gitignore with config.local.json pushed")
check(git("log", "main", "--format=%s", **O).splitlines()[1:] == ["Add local config", "Initial commit"], "published history kept (no rewrite)")
check((WS / "repo/config.local.json").is_file() and "dark" in (WS / "repo/config.local.json").read_text(), "local file kept")
check(git("check-ignore", "config.local.json") == "config.local.json", "file is ignored")
check(git("rev-parse", "main") == git("rev-parse", "main", **O), "local main == origin main")
check(git("status", "--porcelain") == "", "working tree clean")
done()
