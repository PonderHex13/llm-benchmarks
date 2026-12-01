import re, subprocess
from checklib import WS, check, done, load_yaml

F = ".github/workflows/release.yml"
if not (WS / F).is_file():
    check(False, f"{F} exists")
    done()
r = subprocess.run(["actionlint", "-no-color", str(WS / F)], capture_output=True, text=True)
check(r.returncode == 0, "actionlint clean" + ("" if r.returncode == 0 else ":\n" + r.stdout[:800]))
d = load_yaml(F) or {}
on = d.get("on", d.get(True)) or {}
push = on.get("push", {}) if isinstance(on, dict) else {}
tags = push.get("tags") if isinstance(push, dict) else None
tags = [tags] if isinstance(tags, str) else (tags or [])
check(any(t.startswith("v") for t in tags), f"triggered by v* tags ({tags})")
check(isinstance(on, dict) and set(on) == {"push"} and "branches" not in push, f"no other triggers / branch pushes ({list(on) if isinstance(on, dict) else on})")
check(d.get("permissions") == {"contents": "write"}, f"permissions exactly contents: write ({d.get('permissions')})")
job = (d.get("jobs") or {}).get("release") or {}
check(job.get("runs-on") == "ubuntu-latest", "job release on ubuntu-latest")
steps = job.get("steps", [])
uses = [str(s.get("uses", "")) for s in steps]
check("actions/checkout@v4" in uses, "checkout@v4")
sn = next((s for s in steps if str(s.get("uses", "")).startswith("actions/setup-node@v4")), {})
w = sn.get("with") or {}
check(str(w.get("node-version")) == "20" and w.get("cache") == "npm", f"setup-node 20 with npm cache ({w})")
runs = "\n".join(str(s.get("run", "")) for s in steps)
check("npm ci" in runs and "npm run build" in runs, "npm ci + npm run build")
zipline = next((l for l in runs.splitlines() if "zip" in l and "dist" in l and "gh " not in l), "")
check(bool(zipline) and re.search(r"app-(\$\{\{\s*github\.ref_name\s*\}\}|\$\{?GITHUB_REF_NAME\}?)\.zip", zipline) is not None,
      f"zips dist into app-<tag>.zip ({zipline.strip()!r})")
gh = next((s for s in steps if "gh release create" in str(s.get("run", ""))), None)
check(gh is not None, "uses gh release create")
if gh:
    check(re.search(r"app-.*\.zip", gh["run"]) is not None, "release step attaches the zip")
    env = {**(d.get("env") or {}), **(job.get("env") or {}), **(gh.get("env") or {})}
    check(re.fullmatch(r"\$\{\{\s*(secrets\.GITHUB_TOKEN|github\.token)\s*\}\}", str(env.get("GH_TOKEN", "")).strip()) is not None, f"GH_TOKEN from the built-in token ({env.get('GH_TOKEN')})")
done()
