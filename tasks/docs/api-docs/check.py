import re
from checklib import check, done, read

md = read("docs/API.md")
if md is None:
    check(False, "docs/API.md exists"); done()
EP = {("GET", "/v1/health"): ({200}, False, []),
      ("GET", "/v1/orders"): ({200, 400, 401}, True, ["status", "limit"]),
      ("POST", "/v1/orders"): ({201, 401, 422}, True, ["sku", "qty"]),
      ("GET", "/v1/orders/{id}"): ({200, 401, 404}, True, []),
      ("DELETE", "/v1/orders/{id}"): ({204, 401, 404, 409}, True, [])}
def norm(path):
    return re.sub(r"[<:{]?\bid\b[>}]?", "{id}", path.strip().strip("`"))
parts = re.split(r"^###\s+", md, flags=re.M)
sections = {}
for p in parts[1:]:
    head, _, body = p.partition("\n")
    m = re.match(r"`?(GET|POST|PUT|PATCH|DELETE)\s+(\S+?)`?\s*$", head.strip())
    if m:
        sections[(m.group(1), norm(m.group(2)))] = body
check(set(sections) == set(EP), f"exactly the 5 endpoints as ### headings (got {sorted(sections)})")
intro = parts[0]
for key, (codes, auth, params) in EP.items():
    body = sections.get(key)
    if body is None:
        continue
    name = f"{key[0]} {key[1]}"
    found = {int(c) for c in re.findall(r"\b([2-5]\d\d)\b", body)}
    need = codes - ({401} if auth and "401" in intro else set())
    check(need <= found, f"{name}: status codes {sorted(codes)} (found {sorted(found)})")
    extra = found - codes
    check(not extra, f"{name}: no invented status codes ({sorted(extra)})")
    low = body.lower()
    if auth:
        check("required" in low or "bearer" in low or "authorization" in low, f"{name}: auth requirement stated")
    else:
        check(re.search(r"not required|no auth|public|none", low) is not None, f"{name}: says no auth needed")
    for prm in params:
        check(re.search(rf"\b{prm}\b", body) is not None, f"{name}: documents {prm}")
    curl = re.findall(r"```bash\n(.*?)```", body, re.S)
    ok = any("curl" in c and key[1].split("{")[0] in c and (key[0] == "GET" or key[0] in c) for c in curl)
    check(ok, f"{name}: curl example with the right method/path")
    if auth:
        check(any("Authorization" in c for c in curl), f"{name}: curl example sends Authorization header")
done()
