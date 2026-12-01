import yaml
from checklib import WS, check, done, fail

docs = []
for p in sorted((WS / "k8s").glob("*.y*ml")):
    try:
        docs += [(p.name, d) for d in yaml.safe_load_all(p.read_text()) if d]
    except Exception as e:
        fail(f"{p.name} is not valid YAML: {e}")
def find(kind, name=None):
    return next((d for _, d in docs if d.get("kind") == kind and (name is None or d.get("metadata", {}).get("name") == name)), None)

check("s3cr3t-Pa55" not in "".join(p.read_text() for p in (WS / "k8s").glob("*")), "password not in any k8s file")
dep = find("Deployment", "api")
check(dep is not None and dep.get("apiVersion") == "apps/v1", "Deployment api (apps/v1)")
if dep:
    spec = dep.get("spec", {})
    sel = spec.get("selector", {}).get("matchLabels", {})
    labels = spec.get("template", {}).get("metadata", {}).get("labels", {})
    check(bool(sel) and all(labels.get(k) == v for k, v in sel.items()), f"selector {sel} matches pod labels {labels}")
    cs = spec.get("template", {}).get("spec", {}).get("containers", [])
    c = cs[0] if cs else {}
    check(c.get("image") == "ghcr.io/acme/api:2.4.1", f"image from compose ({c.get('image')})")
    check([p.get("containerPort") for p in c.get("ports", [])] == [8000], "containerPort 8000")
    for probe in ["readinessProbe", "livenessProbe"]:
        g = (c.get(probe) or {}).get("httpGet", {})
        check(g.get("path") == "/healthz" and str(g.get("port")) in ("8000", "http"), f"{probe} GET /healthz :8000")
    r = c.get("resources", {})
    check(r.get("requests") == {"cpu": "100m", "memory": "128Mi"} and r.get("limits") == {"cpu": "500m", "memory": "256Mi"}, f"resources ({r})")
    env = {e.get("name"): e for e in c.get("env", [])}
    sk = (env.get("DB_PASSWORD", {}).get("valueFrom") or {}).get("secretKeyRef", {})
    check(sk == {"name": "api-secrets", "key": "db-password"}, f"DB_PASSWORD from secretKeyRef api-secrets/db-password ({sk})")
    from_cm = any((ef.get("configMapRef") or {}).get("name") == "api-config" for ef in c.get("envFrom", [])) or \
        all((env.get(k, {}).get("valueFrom") or {}).get("configMapKeyRef", {}).get("name") == "api-config" for k in ["LOG_LEVEL", "API_URL"])
    check(from_cm, "LOG_LEVEL and API_URL loaded from ConfigMap api-config")
    check(not any("value" in env.get(k, {}) for k in ["LOG_LEVEL", "API_URL", "DB_PASSWORD"]), "no hard-coded env values left")
cm = find("ConfigMap", "api-config")
check(cm is not None and cm.get("data") == {"LOG_LEVEL": "info", "API_URL": "https://api.acme.example"}, f"ConfigMap api-config data ({cm and cm.get('data')})")
svc = find("Service", "api")
check(svc is not None, "Service api exists")
if svc and dep:
    s = svc.get("spec", {})
    check(s.get("type", "ClusterIP") == "ClusterIP", "Service type ClusterIP")
    check(s.get("selector") and all(labels.get(k) == v for k, v in s["selector"].items()), f"Service selector matches pods ({s.get('selector')})")
    ports = s.get("ports", [])
    check(len(ports) == 1 and ports[0].get("port") == 80 and str(ports[0].get("targetPort")) == "8000", f"port 80 -> 8000 ({ports})")
done()
