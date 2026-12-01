import json, re
from checklib import WS, check, done, read

src = read("Dockerfile") or ""
lines, buf = [], ""
for raw in src.splitlines():
    s = raw.strip()
    if not s or s.startswith("#"):
        continue
    buf += " " + s.rstrip("\\").strip() if buf else s.rstrip("\\").strip()
    if not s.endswith("\\"):
        lines.append(buf); buf = ""
ins = [(l.split(None, 1)[0].upper(), l.split(None, 1)[1] if " " in l else "") for l in lines]
froms = [i for i, (k, _) in enumerate(ins) if k == "FROM"]
check(len(froms) >= 2, f"multi-stage build ({len(froms)} FROM)")
images = [ins[i][1].split()[0] for i in froms]
check(all(":" in im and not im.endswith(":latest") or im in [ins[j][1].split()[-1] for j in froms] for im in images), f"no unpinned/latest images ({images})")
check(images and images[-1] == "python:3.12-slim", f"final stage FROM python:3.12-slim ({images[-1] if images else None})")
final = ins[froms[-1]:] if froms else ins
check("sk_live" not in src and not re.search(r"^(ENV|ARG)\s+API_KEY", src, re.M | re.I), "no API key in the Dockerfile")
users = [v.strip() for k, v in final if k == "USER"]
check(users and users[-1].split(":")[0] not in ("root", "0"), f"final stage runs as non-root USER ({users})")
def idx(pred, seq):
    return next((i for i, x in enumerate(seq) if pred(x)), None)
req_copy = idx(lambda x: x[0] in ("COPY", "ADD") and "requirements.txt" in x[1] and "--from" not in x[1], ins)
pip = idx(lambda x: x[0] == "RUN" and "pip install" in x[1], ins)
src_copy = idx(lambda x: x[0] in ("COPY", "ADD") and "--from" not in x[1] and re.search(r"(^|\s)\.(/)?\s+\S+$|app\.py", x[1]) is not None, final)
check(req_copy is not None and pip is not None and req_copy < pip, "requirements.txt copied before pip install")
pip_stage = max(i for i in froms if i <= pip) if pip is not None and froms else None
if pip is not None and pip_stage == froms[-1]:
    check(src_copy is not None and froms[-1] + src_copy > pip, "dependencies installed before the source is copied")
else:
    check(src_copy is not None, "source copied into final stage")
check(pip is not None and "--no-cache-dir" in ins[pip][1], "pip install --no-cache-dir")
apt = [v for k, v in ins if k == "RUN" and "apt-get install" in v]
check(len(apt) >= 1 and all("apt-get update" in v and "--no-install-recommends" in v and "rm -rf /var/lib/apt/lists" in v and "curl" in v for v in apt),
      "curl installed in one RUN with update, --no-install-recommends and list cleanup")
check(not any(k == "RUN" and v.strip() == "apt-get update" for k, v in ins), "no standalone 'RUN apt-get update'")
hc = [v for k, v in final if k == "HEALTHCHECK"]
check(hc and "curl" in hc[-1] and "localhost:8000/healthz" in hc[-1], f"HEALTHCHECK curls /healthz ({hc})")
cmd = [v for k, v in final if k == "CMD"]
try:
    ok = cmd and isinstance(json.loads(cmd[-1]), list)
except Exception:
    ok = False
check(ok, f"CMD in exec form ({cmd})")
check(any(k == "EXPOSE" and "8000" in v for k, v in final), "EXPOSE 8000 kept")
di = [l.strip().rstrip("/") for l in (read(".dockerignore") or "").splitlines()]
check(all(x in di for x in [".git", ".env", "__pycache__"]) or (".git" in di and ".env" in di and any("__pycache__" in x for x in di)), f".dockerignore has .git, .env, __pycache__ ({di})")
done()
