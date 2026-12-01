import re
from checklib import WS, check, done, read

adr = WS / "docs/adr"
new = [p for p in adr.glob("0002-*.md")]
check(len(new) == 1, f"exactly one docs/adr/0002-*.md ({[p.name for p in new]})")
if new:
    p = new[0]
    check(re.fullmatch(r"0002-[a-z0-9]+(-[a-z0-9]+)*\.md", p.name) is not None, f"kebab-case file name ({p.name})")
    md = p.read_text()
    check(re.match(r"#\s*2\.\s+\S", md) is not None, "title in style '# 2. ...'")
    secs = [s.strip() for s in re.findall(r"^##\s+(.+)$", md, re.M)]
    check(secs == ["Status", "Context", "Options considered", "Decision", "Consequences"], f"same sections in same order ({secs})")
    status = re.search(r"^##\s+Status\s*\n+(.+)$", md, re.M)
    check(status is not None and status.group(1).strip().strip("*") == "Proposed", f"status Proposed ({status.group(1) if status else None})")
    low = md.lower()
    check("rabbitmq" in low and "redis streams" in low, "both options described")
    dec = re.search(r"^##\s+Decision\s*\n(.*?)(?=^##\s)", md, re.M | re.S)
    check(dec is not None and "redis" in dec.group(1).lower() and "rabbitmq" not in dec.group(1).lower().replace("instead of rabbitmq", ""),
          "decision section chooses Redis Streams")
    cons = re.search(r"^##\s+Consequences\s*\n(.*)", md, re.M | re.S)
    c = cons.group(1).lower() if cons else ""
    check(("dead" in c or "dlq" in c) and "retr" in c, "consequences mention own retries / dead-letter handling (the downside)")
    check(re.search(r"\]\((\./)?0001-use-postgres\.md\)", md) is not None, "relative link to ADR 0001")
    idx = read("docs/adr/README.md") or ""
    check("[Use PostgreSQL as the main database](0001-use-postgres.md) | Accepted" in idx, "index keeps ADR 1 row")
    row = next((l for l in idx.splitlines() if p.name in l), "")
    check(bool(row) and "Proposed" in row and re.match(r"\|\s*2\s*\|", row) is not None, f"index has row for ADR 2 with link + Proposed ({row!r})")
from pathlib import Path
check((WS / "docs/adr/0001-use-postgres.md").read_text() == Path("files/docs/adr/0001-use-postgres.md").read_text(), "ADR 0001 untouched")
done()
