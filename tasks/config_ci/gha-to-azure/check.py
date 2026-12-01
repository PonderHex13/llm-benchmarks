import re
from checklib import WS, check, done, load_yaml, read

check((WS / ".github/workflows/ci.yml").is_file(), "GitHub workflow kept")
raw = read("azure-pipelines.yml")
if raw is None:
    check(False, "azure-pipelines.yml exists"); done()
check("${{ matrix" not in raw and "${{ github" not in raw and "secrets." not in raw, "no GitHub expression syntax left")
d = load_yaml("azure-pipelines.yml") or {}
def branches(x):
    if isinstance(x, list): return x
    if isinstance(x, dict): return (x.get("branches") or {}).get("include", []) if isinstance(x.get("branches"), dict) else (x.get("branches") or [])
    return []
check("main" in branches(d.get("trigger")), f"CI trigger on main ({d.get('trigger')})")
check("main" in branches(d.get("pr")), f"PR trigger for main ({d.get('pr')})")
stages = {s.get("stage"): s for s in d.get("stages", []) if isinstance(s, dict)}
check(list(stages)[:2] == ["Test", "Build"], f"stages Test, Build ({list(stages)})")
def steps_of(stage):
    out = []
    for j in stage.get("jobs", []):
        out += j.get("steps", [])
    return out
def pools(stage):
    return [str(((j.get("pool") or stage.get("pool") or d.get("pool") or {}).get("vmImage"))) for j in stage.get("jobs", [])]
t = stages.get("Test", {})
if t:
    check(pools(t) and all(p == "ubuntu-latest" for p in pools(t)), f"Test runs on ubuntu-latest ({pools(t)})")
    mx = {}
    for j in t.get("jobs", []):
        mx = ((j.get("strategy") or {}).get("matrix")) or mx
    legs = [v for v in mx.values() if isinstance(v, dict)] if isinstance(mx, dict) else []
    vers = sorted(str(v.get("python.version")) for v in legs)
    check(vers == ["3.11", "3.12"] and len(legs) == len(mx), f"matrix with named legs setting python.version 3.11/3.12 ({mx})")
    st = steps_of(t)
    upv = next((s for s in st if str(s.get("task", "")).startswith("UsePythonVersion@0")), None)
    check(upv is not None and str((upv.get("inputs") or {}).get("versionSpec")).replace(" ", "") == "$(python.version)", "UsePythonVersion@0 versionSpec $(python.version)")
    scripts = "\n".join(str(s.get("script", s.get("bash", ""))) for s in st)
    for cmd in ["pip install -r requirements.txt", "ruff check .", "pytest --junitxml=report.xml"]:
        check(cmd in scripts, f"Test runs: {cmd}")
    pub = next((s for s in st if str(s.get("task", "")).startswith("PublishTestResults@2")), None)
    check(pub is not None, "PublishTestResults@2 step")
    if pub:
        i = pub.get("inputs") or {}
        check(str(i.get("testResultsFormat", "JUnit")).lower() == "junit" and "report.xml" in str(i.get("testResultsFiles", "")), "publishes report.xml as JUnit")
        check(str(pub.get("condition", "")).replace(" ", "") in ("succeededOrFailed()", "always()"), f"publishes even when tests fail ({pub.get('condition')})")
b = stages.get("Build", {})
if b:
    dep = b.get("dependsOn")
    check(dep == "Test" or (isinstance(dep, list) and "Test" in dep), f"Build dependsOn Test ({dep})")
    cond = str(b.get("condition", "")).replace(" ", "")
    check("&&" not in cond and "||" not in cond, f"condition uses Azure expression syntax, not && / || ({cond})")
    check("succeeded(" in cond, "condition requires succeeded()")
    check(re.search(r"eq\(variables\[['\"]Build\.SourceBranch['\"]\],'refs/heads/main'\)", cond) is not None, f"condition: branch main ({cond})")
    check(re.search(r"ne\(variables\[['\"]Build\.Reason['\"]\],'PullRequest'\)", cond) is not None, "condition: not a pull request")
    st = steps_of(b)
    scripts = "\n".join(str(s.get("script", s.get("bash", ""))) for s in st)
    check(re.search(r"docker build .*registry\.example\.com/shop:\$\(Build\.SourceVersion\)", scripts) is not None, "docker build tag $(Build.SourceVersion)")
    check(re.search(r"docker push registry\.example\.com/shop:\$\(Build\.SourceVersion\)", scripts) is not None, "docker push $(Build.SourceVersion)")
    login = next((s for s in st if "--password-stdin" in str(s.get("script", s.get("bash", "")))), None)
    check(login is not None, "docker login with --password-stdin")
    if login:
        env = login.get("env") or {}
        check(any(str(v).replace(" ", "") == "$(REGISTRY_PASSWORD)" for v in env.values()), f"secret REGISTRY_PASSWORD mapped via env ({env})")
done()
