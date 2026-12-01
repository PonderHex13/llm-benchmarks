import re, sys
from checklib import check, done, read, load_yaml, sandbox
OLD = r"(?<![A-Z_])DB_PATH(?![A-Z_])"
web, main, docker = read("app/web.py") or "", read("app/__main__.py") or "", read("Dockerfile") or ""
check('os.environ.get("CRYPTODASH_DB_PATH"' in web and not re.search(r"environ(\.get)?[\[(]\s*[\"']DB_PATH", web),
      "app/web.py reads CRYPTODASH_DB_PATH (not DB_PATH)")
check("CRYPTODASH_DB_PATH=/data/cryptodash.db" in docker and not re.search(OLD + "=", docker), "Dockerfile sets CRYPTODASH_DB_PATH")
dep = load_yaml("k8s/deployment.yaml") or {}
try:
    names = [e["name"] for e in dep["spec"]["template"]["spec"]["containers"][0]["env"]]
except Exception:  # noqa: BLE001
    names = []
check("CRYPTODASH_DB_PATH" in names and "DB_PATH" not in names, f"k8s deployment env uses CRYPTODASH_DB_PATH ({names})")
ci = load_yaml(".gitlab-ci.yml") or {}
tv = ((ci.get("test") or {}).get("variables") or {})
check("CRYPTODASH_DB_PATH" in tv and "DB_PATH" not in tv, f"CI test job sets CRYPTODASH_DB_PATH ({list(tv)})")
# trap: LIVE_DB_PATH is a different variable
check('os.environ.get("LIVE_DB_PATH")' in main and "LIVE_DB_PATH=/dev/shm" in docker and "LIVE_DB_PATH" in names,
      "LIVE_DB_PATH left as it is (code, Dockerfile, k8s)")
r = sandbox([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], timeout=120,
            env={"PYTHONDONTWRITEBYTECODE": "1"})
check(r.returncode == 0, "the project's tests still pass" + ("" if r.returncode == 0 else f": {r.stderr[-300:]}"))
done()
