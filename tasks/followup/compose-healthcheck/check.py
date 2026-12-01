from checklib import check, done, load_yaml
d = load_yaml("docker-compose.yml") or {}
s = d.get("services") or {}
web, db, redis = s.get("web") or {}, s.get("db") or {}, s.get("redis") or {}
def hc(svc, word):
    t = (svc.get("healthcheck") or {}).get("test")
    return word in (" ".join(t) if isinstance(t, list) else str(t or ""))
dep = web.get("depends_on") or {}
cond = lambda name: isinstance(dep, dict) and (dep.get(name) or {}).get("condition") == "service_healthy"
check(hc(db, "pg_isready"), "db healthcheck uses pg_isready")
check(cond("db"), "web waits for db: condition service_healthy")
check(redis.get("image") == "redis:7-alpine", f"redis service with image redis:7-alpine ({redis.get('image')})")
check(hc(redis, "redis-cli") and hc(redis, "ping"), "redis healthcheck: redis-cli ping")
check(cond("redis"), "web waits for redis: condition service_healthy")
check(web.get("ports") == ["8000:8000"] and web.get("build") == "." and
      (web.get("environment") or {}).get("REDIS_URL") == "redis://redis:6379/0", "web otherwise unchanged")
check(db.get("image") == "postgres:16" and db.get("volumes") == ["dbdata:/var/lib/postgresql/data"] and
      (db.get("environment") or {}).get("POSTGRES_DB") == "app", "db otherwise unchanged")
check(set(s) == {"web", "db", "redis"} and "dbdata" in (d.get("volumes") or {}), "no other services/volumes changed")
done()
