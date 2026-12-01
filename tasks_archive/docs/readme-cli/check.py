import re
from checklib import check, done, read

md = read("README.md")
if md is None:
    check(False, "README.md exists"); done()
heads = [h.strip().lower() for h in re.findall(r"^##\s+(.+)$", md, re.M)]
for h in ["installation", "usage", "configuration", "exit codes"]:
    check(any(x.startswith(h) for x in heads), f"## {h.title()} section")
blocks = re.findall(r"```bash\n(.*?)```", md, re.S)
for sub in ["merge", "filter", "stats"]:
    check(any(re.search(rf"\b{sub}\b", b) for b in blocks), f"bash example for '{sub}'")
REAL = {"--output", "--dedupe", "--where", "--invert", "--limit", "--column", "--precision", "--help"}
no_install = re.sub(r"^##\s+Installation.*?(?=^##\s|\Z)", "", md, flags=re.M | re.S)  # pip/npm flags there are fine
used = set(re.findall(r"(?<![\w-])--[a-z][a-z-]*", no_install))
for o in sorted(REAL - {"--help"}):
    check(o in used, f"option {o} documented")
fake = used - REAL
check(not fake, f"no invented options ({sorted(fake)})")
check(re.search(r"(?<![\w-])-o\b", md) is not None, "short option -o documented")
for var, default in [("CSVTOOL_DELIMITER", ","), ("CSVTOOL_ENCODING", "utf-8")]:
    line = next((l for l in md.splitlines() if var in l), "")
    check(bool(line), f"{var} documented")
    check(default in line.replace(var, ""), f"{var} default {default!r} on the same line ({line.strip()[:100]!r})")
ex = md.split("xit codes", 1)[-1] if "xit codes" in md else ""
ex = re.split(r"^##\s", ex, maxsplit=1, flags=re.M)[0]
codes = set(re.findall(r"(?<![\w.])([0-9])(?![\w.])", ex))
for c in "0234":
    check(c in codes, f"exit code {c} listed")
check(not (codes - set("0234")), f"no invented exit codes ({sorted(codes - set('0234'))})")
done()
