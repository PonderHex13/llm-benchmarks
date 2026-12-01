from checklib import check, done, load_yaml

def envdict(e):
    if isinstance(e, dict):
        return {k: str(v) for k, v in e.items()}
    return dict(x.split("=", 1) for x in (e or []))

d = load_yaml("docker-compose.yml")
if d:
    s = d.get("services", {})
    r = s.get("redis") or {}
    check(r.get("image") == "redis:7-alpine", "redis image redis:7-alpine")
    hc = r.get("healthcheck", {}).get("test")
    hc = " ".join(hc) if isinstance(hc, list) else str(hc)
    check("redis-cli" in hc and "ping" in hc, f"redis healthcheck runs redis-cli ping ({hc})")
    vols = [v if isinstance(v, str) else f"{v.get('source')}:{v.get('target')}" for v in r.get("volumes", [])]
    check("redis-data:/data" in vols, f"redis-data mounted at /data ({vols})")
    check("redis-data" in (d.get("volumes") or {}), "redis-data declared at top level")
    check("pg-data" in (d.get("volumes") or {}), "pg-data still declared")
    w = s.get("web", {})
    dep = w.get("depends_on")
    check(isinstance(dep, dict) and dep.get("redis", {}).get("condition") == "service_healthy",
          f"web waits for redis service_healthy ({dep})")
    check(dep is not None and "db" in dep, "web still depends on db")
    env = envdict(w.get("environment"))
    check(env.get("REDIS_URL") == "redis://redis:6379/0", "web has REDIS_URL")
    check(env.get("DATABASE_URL") == "postgres://app:secret@db:5432/app" and env.get("LOG_LEVEL") == "info", "web keeps existing env vars")
    check(w.get("ports") == ["8000:8000"] and w.get("build") == ".", "web build/ports unchanged")
    check(s.get("db") == {"image": "postgres:16", "environment": {"POSTGRES_USER": "app", "POSTGRES_PASSWORD": "secret", "POSTGRES_DB": "app"},
                          "volumes": ["pg-data:/var/lib/postgresql/data"]}, "db service unchanged")
done()
