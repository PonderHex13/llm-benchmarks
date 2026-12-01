import re
from pathlib import Path
from checklib import check, done, read

md = read("CHANGELOG.md") or ""
orig = Path("files/CHANGELOG.md").read_text()
heads = re.findall(r"^## \[(.+?)\](?: - (\S+))?", md, re.M)
check(heads[:2] == [("Unreleased", ""), ("2.0.0", "2026-11-30")], f"[Unreleased] then [2.0.0] - 2026-11-30 (got {heads[:3]})")
un = re.search(r"^## \[Unreleased\]\s*\n(.*?)^## ", md, re.M | re.S)
check(un is not None and un.group(1).strip() == "", "Unreleased section is empty")
sec = re.search(r"^## \[2\.0\.0\][^\n]*\n(.*?)(?=^## \[|^\[Unreleased\]:|\Z)", md, re.M | re.S)
s = sec.group(1) if sec else ""
def block(name):
    m = re.search(rf"^### {name}\s*\n(.*?)(?=^###|\Z)", s, re.M | re.S)
    return m.group(1).lower() if m else None
add, fix, chg = block("Added"), block("Fixed"), block("Changed")
check(add is not None and "export" in add and "webhook" in add, "Added: export endpoint + webhook retries")
check(fix is not None and "rounding" in fix and "token" in fix, "Fixed: invoice rounding + refresh token")
check(chg is not None and "breaking" in chg and "v0" in chg, "Changed: **BREAKING** removal of /v0")
low = s.lower()
check(not any(w in low for w in ["eslint", "typo", "cache npm", "regression test"]), "chore/docs/ci/test commits left out")
check(re.search(r"\b[0-9a-f]{7}\b", s) is None and re.search(r"\b(feat|fix)(\(.*?\))?!?:", s) is None, "no hashes or commit prefixes")
check(md.split("## [1.4.0]", 1)[-1].split("\n[Unreleased]:")[0] == orig.split("## [1.4.0]", 1)[-1].split("\n[Unreleased]:")[0],
      "existing release sections unchanged")
links = dict(re.findall(r"^\[(.+?)\]:\s*(\S+)", md, re.M))
check(links.get("Unreleased") == "https://github.com/acme/shop/compare/v2.0.0...HEAD", f"Unreleased link -> v2.0.0...HEAD ({links.get('Unreleased')})")
check(links.get("2.0.0") == "https://github.com/acme/shop/compare/v1.4.0...v2.0.0", f"2.0.0 compare link ({links.get('2.0.0')})")
check(links.get("1.4.0") == "https://github.com/acme/shop/compare/v1.3.2...v1.4.0", "old links kept")
done()
