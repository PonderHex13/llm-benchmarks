import re
from checklib import check, done, read

md = read("ARCHITECTURE.md")
if md is None:
    check(False, "ARCHITECTURE.md exists"); done()
SERVICES = {"gateway": ("nginx:1.27", {"443:443", "80:80"}), "web": ("ghcr.io/acme/web:3.1", set()),
            "api": ("ghcr.io/acme/api:3.1", set()), "worker": ("ghcr.io/acme/api:3.1", set()),
            "postgres": ("postgres:16", {"5432:5432"}), "redis": ("redis:7-alpine", set()),
            "minio": ("minio/minio:RELEASE.2026-10-01", {"9001:9001"})}
EDGES = {("gateway", "web"), ("gateway", "api"), ("api", "postgres"), ("api", "redis"), ("api", "minio"),
         ("worker", "redis"), ("worker", "postgres")}
first = md.split("```", 1)[0]
check(len(re.sub(r"^#.*$", "", first, flags=re.M).strip()) > 40, "overview paragraph before the diagram")
m = re.search(r"```mermaid\s*\n(.*?)```", md, re.S)
check(m is not None, "mermaid block")
if m:
    body = m.group(1)
    check(re.match(r"\s*(flowchart|graph)\b", body) is not None, "flowchart diagram")
    node = r"([A-Za-z_][\w-]*)\s*(?:\[[^\]]*\]|\(\[?[^)]*\]?\)|\(\([^)]*\)\)|\[\([^)]*\)\]|\{[^}]*\})?"
    edges = set()
    for line in body.splitlines():
        line = line.split("%%")[0]
        parts = re.split(r"\s*(?:-->|---|==>|-\.->)(?:\|[^|]*\|)?\s*", line.strip())
        if len(parts) < 2: continue
        ids = [re.match(node, p.strip()).group(1) if re.match(node, p.strip()) else None for p in parts]
        for a, b in zip(ids, ids[1:]):
            if a and b: edges.add((a, b))
    for e in sorted(EDGES):
        check(e in edges, f"arrow {e[0]} --> {e[1]}")
    extra = edges - EDGES
    check(not extra, f"no invented arrows ({sorted(extra)})")
sv = re.search(r"^##\s+Services\s*\n(.*?)(?=^##\s|\Z)", md, re.M | re.S)
check(sv is not None, "## Services section")
rows = {}
for l in (sv.group(1) if sv else "").splitlines():
    cells = [c.strip().strip("`") for c in l.strip().strip("|").split("|")]
    if len(cells) >= 3 and cells[0] in SERVICES:
        rows[cells[0]] = cells
for name, (img, ports) in SERVICES.items():
    r = rows.get(name)
    if not r:
        check(False, f"table row for {name}"); continue
    got_ports = set(re.findall(r"\d+:\d+", r[2]))
    ok = r[1] == img and got_ports == ports and (ports or r[2] in {"-", "—", "–", ""})
    check(ok, f"{name}: image {img}, ports {sorted(ports) or '-'} (got {r[1]!r}, {r[2]!r})")
done()
