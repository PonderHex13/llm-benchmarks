import re
from checklib import WS, check, done, load_yaml, read

def parse_env(text):
    out = {}
    for line in (text or "").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip().strip('"').strip("'")
    return out

raw = read("docker-compose.yml") or ""
check("hunter2-db" not in raw and "k9-very-secret-key" not in raw, "no secret values in docker-compose.yml")
env = parse_env(read(".env"))
SECRETS = {"hunter2-db", "k9-very-secret-key"}
check(SECRETS <= set(env.values()), f".env holds the secret values ({sorted(env)})")
ex = parse_env(read(".env.example"))
check(set(ex) == set(env) and all(v == "" for v in ex.values()), f".env.example: same keys, empty values ({ex})")
check(".env" in (read(".gitignore") or "").split() and "__pycache__/" in (read(".gitignore") or ""), ".env added to .gitignore (old entries kept)")
check(re.search(r"^x-app-env:\s*&app-env", raw, re.M) is not None, "x-app-env: &app-env extension field")
check(len(re.findall(r"^\s*-?\s*DATABASE_HOST\s*[:=]", raw, re.M)) == 1, "shared env defined once")

def subst(v):
    return re.sub(r"\$\{(\w+)\}", lambda m: env.get(m.group(1), "<unset>"), str(v))
def envmap(e):
    if isinstance(e, list):
        e = dict(x.split("=", 1) for x in e)
    return {k: subst(v) for k, v in (e or {}).items()}
d = load_yaml("docker-compose.yml")
if d:
    s = d.get("services", {})
    APP = {"DATABASE_HOST": "db", "DATABASE_USER": "shop", "DATABASE_PASSWORD": "hunter2-db", "SECRET_KEY": "k9-very-secret-key", "LOG_LEVEL": "info"}
    for name in ["api", "worker"]:
        got = envmap(s.get(name, {}).get("environment"))
        check(got == APP, f"{name}: resolved environment unchanged ({got})")
    check(envmap(s.get("db", {}).get("environment")) == {"POSTGRES_USER": "shop", "POSTGRES_PASSWORD": "hunter2-db"}, "db: resolved environment unchanged")
    check(all(s.get(n, {}).get("restart") == "unless-stopped" for n in ["api", "worker", "db"]), "restart: unless-stopped on all services")
    check(s.get("api", {}).get("image") == "ghcr.io/acme/shop:1.8" and s.get("api", {}).get("ports") == ["8000:8000"]
          and s.get("worker", {}).get("command") == ["celery", "-A", "shop", "worker"] and s.get("db", {}).get("image") == "postgres:16",
          "images/ports/commands unchanged")
done()
