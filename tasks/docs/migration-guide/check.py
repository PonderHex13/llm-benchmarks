import re
import yaml
from checklib import check, done, read, fail

md = read("MIGRATION.md")
if md is None:
    check(False, "MIGRATION.md exists"); done()
check(re.match(r"#\s+Upgrading from 2\.x to 3\.0", md) is not None, "title 'Upgrading from 2.x to 3.0'")
secs = re.split(r"^##\s+", md, flags=re.M)[1:]
heads = [s.split("\n", 1)[0].strip() for s in secs]
check(len(heads) == 5 and heads[-1].lower().startswith("checklist"), f"4 breaking-change sections + Checklist ({heads})")
body = {h: s for h, s in zip(heads, secs)}
CHANGES = {"listen": (r"listen", r"address"), "retries": (r"retries", r"http"), "verbose": (r"--verbose", r"--log-level debug"), "python": (r"3\.9", r"3\.10")}
for key, (a, b) in CHANGES.items():
    sec = next((s for h, s in body.items() if not h.lower().startswith("checklist") and re.search(a, s) and re.search(b, s)), None)
    check(sec is not None, f"section covering {key} ({a} -> {b})")
blocks = re.findall(r"```ya?ml\n(.*?)```", md, re.S)
parsed = []
for blk in blocks:
    try:
        parsed.append(yaml.safe_load(blk))
    except Exception as e:
        fail(f"yaml block is not valid YAML: {e}")
def has(path):
    for p in parsed:
        cur = p
        for k in path:
            if not isinstance(cur, dict) or k not in cur:
                cur = None; break
            cur = cur[k]
        if cur is not None:
            return True
    return False
ytext = "\n".join(blocks)
check(re.search(r"^\s+listen:", ytext, re.M) and re.search(r"^\s+address:", ytext, re.M), "yaml before/after for server.listen -> server.address")
check(re.search(r"^retries:", ytext, re.M) and re.search(r"^\s+retries:", ytext, re.M), "yaml before/after for retries -> http.retries")
low = md.lower()
nb = [x for x in ["timeout_ms", "color", "empty"] if x in "".join(s for h, s in body.items() if not h.lower().startswith("checklist")).lower()]
check(not nb, f"non-breaking changes not presented as breaking ({nb})")
cl = body.get(heads[-1], "") if heads else ""
items = re.findall(r"^\s*[-*]\s+\[ \]\s+(.+)$", cl, re.M)
check(len(items) == 4, f"checklist has 4 '- [ ]' items ({len(items)})")
done()
