import subprocess
from checklib import WS, check, done, load_yaml

F = ".github/workflows/ci.yml"
r = subprocess.run(["actionlint", "-no-color", str(WS / F)], capture_output=True, text=True)
check(r.returncode == 0, "actionlint clean" + ("" if r.returncode == 0 else ":\n" + r.stdout[:800]))
d = load_yaml(F)
if d:
    on = d.get("on", d.get(True))
    check(isinstance(on, dict) and "pull_request" in on and on.get("push", {}).get("branches") == ["main"], "triggers kept (push main + pull_request)")
    jobs = d.get("jobs", {})
    t = jobs.get("test", {})
    check(t.get("runs-on") == "ubuntu-latest", "test runs-on ubuntu-latest")
    mx = (t.get("strategy") or {}).get("matrix") or {}
    vals = next((v for v in mx.values() if isinstance(v, list)), [])
    check(sorted(map(str, vals)) == ["3.11", "3.12", "3.13"], f"matrix 3.11/3.12/3.13 as strings ({vals})")
    steps = t.get("steps", [])
    uses = [s.get("uses", "") for s in steps]
    check("actions/checkout@v4" in uses, "checkout@v4 in test")
    sp = next((s for s in steps if str(s.get("uses", "")).startswith("actions/setup-python@v5")), None)
    check(sp is not None and (sp.get("with") or {}).get("cache") == "pip", "setup-python@v5 with cache: pip")
    if sp and mx:
        key = next(k for k, v in mx.items() if isinstance(v, list)) if any(isinstance(v, list) for v in mx.values()) else None
        check(key is not None and f"matrix.{key}" in str((sp.get("with") or {}).get("python-version")), "python-version uses the matrix variable")
    runs = " ".join(str(s.get("run", "")) for s in steps)
    check("pip install -r requirements.txt" in runs and "pytest" in runs, "installs requirements and runs pytest")
    dp = jobs.get("deploy", {})
    needs = dp.get("needs")
    check(needs == "test" or (isinstance(needs, list) and "test" in needs), f"deploy needs test ({needs})")
    cond = str(dp.get("if", ""))
    check("refs/heads/main" in cond and ("push" in cond), f"deploy only on push to main (if: {cond!r})")
    dsteps = dp.get("steps", [])
    check(any("deploy.sh" in str(s.get("run", "")) and "DEPLOY_TOKEN" in (s.get("env") or {}) for s in dsteps), "deploy step kept")
done()
