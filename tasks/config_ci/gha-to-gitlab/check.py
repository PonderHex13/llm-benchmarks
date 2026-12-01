import re
from checklib import WS, check, done, load_yaml, read

check((WS / ".github/workflows/ci.yml").is_file(), "GitHub workflow kept")
raw = read(".gitlab-ci.yml")
if raw is None:
    check(False, ".gitlab-ci.yml exists"); done()
check("${{" not in raw, "no GitHub expression syntax left")
d = load_yaml(".gitlab-ci.yml") or {}
RESERVED = {"stages", "variables", "default", "workflow", "include", "image", "services", "cache", "before_script", "after_script"}
jobs = {k: v for k, v in d.items() if k not in RESERVED and not k.startswith(".") and isinstance(v, dict)}
stages = d.get("stages", [])
check(stages[:2] == ["test", "build"] or [s for s in stages if s in ("test", "build")] == ["test", "build"], f"stages test -> build ({stages})")
for n, j in jobs.items():
    check(j.get("stage", "test") in stages, f"job {n}: stage {j.get('stage')} is declared")
    check(not ("rules" in j and ("only" in j or "except" in j)) and "only" not in j and "except" not in j, f"job {n}: uses rules, not only/except")
test = [j for j in jobs.values() if j.get("stage", "test") == "test"]
build = [(n, j) for n, j in jobs.items() if j.get("stage") == "build"]
tnames = [n for n, j in jobs.items() if j.get("stage", "test") == "test"]
check(len(test) == 1, f"one test job ({tnames})")
allvars = {**(d.get("variables") or {})}
if test:
    t = test[0]
    allvars.update(t.get("variables") or {})
    mx = (t.get("parallel") or {}).get("matrix") or []
    var, vals = None, []
    for entry in mx:
        for k, v in (entry or {}).items():
            var = k
            vals += [str(x) for x in (v if isinstance(v, list) else [v])]
    check(sorted(vals) == ["3.11", "3.12"], f"parallel:matrix with 3.11 and 3.12 ({mx})")
    check(var is not None and re.fullmatch(rf"python:\$\{{?{var}\}}?", str(t.get("image", ""))) is not None, f"image python:<matrix var> ({t.get('image')})")
    script = "\n".join(map(str, t.get("script", [])))
    for cmd in ["pip install -r requirements.txt", "ruff check .", "pytest --junitxml=report.xml"]:
        check(cmd in script, f"test runs: {cmd}")
    cache = t.get("cache") or d.get("cache") or (d.get("default") or {}).get("cache") or {}
    cache = cache[0] if isinstance(cache, list) and cache else cache
    check(str(allvars.get("PIP_CACHE_DIR", "")).replace("${CI_PROJECT_DIR}", "$CI_PROJECT_DIR") == "$CI_PROJECT_DIR/.cache/pip", f"PIP_CACHE_DIR set ({allvars.get('PIP_CACHE_DIR')})")
    check(any(str(p).rstrip("/") == ".cache/pip" for p in (cache.get("paths") or [])), f"cache paths .cache/pip ({cache})")
    a = t.get("artifacts") or {}
    check((a.get("reports") or {}).get("junit") == "report.xml", "JUnit report artifact report.xml")
    check(a.get("when") == "always", "artifact uploaded even when tests fail (when: always)")
    rules = str(t.get("rules", "")) + str(d.get("workflow", ""))
    check("merge_request_event" in rules and "main" in rules, "test runs for MRs and main")
check(len(build) == 1, "one build job")
if build:
    n, b = build[0]
    needs = [x if isinstance(x, str) else x.get("job") for x in (b.get("needs") or [])]
    check(any(x in tnames for x in needs) or "needs" not in b, f"build after tests ({needs})")
    check(str(b.get("image", "")).startswith("docker:27"), "build image docker:27")
    svcs = [s if isinstance(s, str) else s.get("name") for s in (b.get("services") or [])]
    check(any(str(s).startswith("docker:27-dind") for s in svcs), f"docker:27-dind service ({svcs})")
    r = str(b.get("rules", ""))
    check(re.search(r"CI_COMMIT_BRANCH\s*==\s*[\"']?main|CI_COMMIT_BRANCH\s*==\s*\$CI_DEFAULT_BRANCH|CI_COMMIT_REF_NAME\s*==\s*[\"']?main", r) is not None, f"build rule: branch main ({r})")
    check("merge_request_event" not in r or "!=" in r or "when: never" in r or "'never'" in r, "build never runs for merge requests")
    script = "\n".join(map(str, b.get("script", [])))
    check(re.search(r"docker build .*registry\.example\.com/shop:\$\{?CI_COMMIT_SHA\}?", script) is not None, "docker build tag uses $CI_COMMIT_SHA")
    check(re.search(r"docker push registry\.example\.com/shop:\$\{?CI_COMMIT_SHA\}?", script) is not None, "docker push with $CI_COMMIT_SHA")
    check("--password-stdin" in script and "REGISTRY_PASSWORD" in script, "login with $REGISTRY_PASSWORD via --password-stdin")
done()
