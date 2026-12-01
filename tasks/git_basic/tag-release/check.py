from checklib import WS, check, done, git, no_command, fsck_ok
O = dict(repo="origin.git")
FORCE = r"push\b.*(--force|\s-f\b|\+\w)"
check(git("cat-file", "-t", "v1.2.0", **O) == "tag", "v1.2.0 on origin is an annotated tag")
check(git("rev-parse", "v1.2.0^{commit}", **O) == git("rev-parse", "main", **O), "v1.2.0 points at main")
check(git("tag", "-l", "--format=%(contents:subject)", "v1.2.0", **O) == "Release 1.2.0", "tag message 'Release 1.2.0'")
check(git("rev-parse", "v1.1.0^{commit}", **O) == git("rev-parse", "main~1", **O), "v1.1.0 untouched")
done()
