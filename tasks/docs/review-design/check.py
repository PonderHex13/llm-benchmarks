import re
from checklib import check, done, read

md = read("docs/review.md")
if md is None:
    check(False, "docs/review.md exists"); done()
find = re.search(r"^##\s+Findings\s*\n(.*?)(?=^##\s|\Z)", md, re.M | re.S)
good = re.search(r"^##\s+Looks good\s*\n(.*?)(?=^##\s|\Z)", md, re.M | re.S)
check(find is not None and good is not None, "## Findings and ## Looks good sections")
subs = re.split(r"^###\s+", find.group(1) if find else "", flags=re.M)[1:]
check(len(subs) >= 3, f"at least 3 findings ({len(subs)})")
FLAWS = {
    "database single point of failure / no backups": r"backup|single point|replica|high availability|\bHA\b|failover",
    "admin service public without auth": r"auth|login|sso|access control|obscurity|allowlist|vpn",
    "unbounded in-memory webhook list": r"unbounded|in-memory|in memory|lost on restart|persistent queue|memory|durable",
}
TOPIC = {"database single point of failure / no backups": r"database|postgres",
         "admin service public without auth": r"admin",
         "unbounded in-memory webhook list": r"webhook"}
for name, pat in FLAWS.items():
    hit = [s for s in subs if re.search(TOPIC[name], s, re.I) and re.search(pat, s, re.I)]
    check(bool(hit), f"finding: {name}")
    if hit:
        s = hit[0]
        check(re.search(r"severity\W*\s*(high|medium|low)|^\W*(high|medium|low)\b", s, re.I | re.M) is not None, f"{name}: has a severity")
        check(re.search(r"fix|recommend|should|use |instead", s, re.I) is not None, f"{name}: proposes a fix")
for name in ["database single point of failure / no backups", "admin service public without auth"]:
    hit = [s for s in subs if re.search(TOPIC[name], s, re.I) and re.search(FLAWS[name], s, re.I)]
    check(bool(hit) and re.search(r"severity\W*\s*high|^\W*high\b", hit[0], re.I | re.M) is not None, f"{name}: rated High")
FINE = {"Redis sessions cache (1 GB, allkeys-lru)": r"redis|allkeys|lru|eviction"}
for name, pat in FINE.items():
    flagged = [s.split("\n", 1)[0] for s in subs if re.search(pat, s.split("\n", 1)[0], re.I)]
    check(not flagged, f"does not flag {name} as a problem ({flagged})")
done()
