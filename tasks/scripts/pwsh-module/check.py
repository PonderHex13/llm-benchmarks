import json, shutil
from checklib import WS, check, done, sandbox, pwsh

t = WS / "_t"
shutil.rmtree(t, ignore_errors=True)
(t / "data" / "deep").mkdir(parents=True)
for name, mb in [("data/small.bin", 0.5), ("data/two.bin", 2), ("data/deep/three.bin", 3), ("data/deep/onepointfive.bin", 1.5)]:
    with open(t / name, "wb") as f:
        f.truncate(int(mb * 1024 * 1024))

M = str(WS / "Utils.psm1")
def ps(code):
    r = sandbox([pwsh(), "-NoProfile", "-NonInteractive", "-Command",
                 f"$ErrorActionPreference='Stop'; Import-Module '{M}'; {code}"], cwd=t, timeout=60)
    return r

cases = {"  Čevapčiči & Žganci — 2024!! ": "cevapcici-zganci-2024", "Hello World": "hello-world",
         "Crème brûlée -- Recipe": "creme-brulee-recipe", "already-a-slug": "already-a-slug"}
for inp, exp in cases.items():
    r = ps(f"ConvertTo-Slug '{inp}'")
    check(r.stdout.strip() == exp, f"ConvertTo-Slug {inp!r} -> {exp!r} (got {r.stdout.strip()!r} {r.stderr.strip()[:150]})")

r = ps("Get-LargeFiles -Path ./data -MinSizeMB 1 -Top 2 | ConvertTo-Json -Compress")
try:
    data = json.loads(r.stdout)
    data = data if isinstance(data, list) else [data]
    check([d["Name"] for d in data] == ["three.bin", "two.bin"], f"Top 2 >=1MB biggest first: {[d.get('Name') for d in data]}")
    check([d["SizeMB"] for d in data] == [3, 2], f"SizeMB values: {[d.get('SizeMB') for d in data]}")
    check(all(d.get("FullName", "").endswith(d["Name"]) for d in data), "FullName present")
except Exception as e:
    check(False, f"Get-LargeFiles output parse ({e}): {r.stdout[:200]} {r.stderr[:300]}")

r = ps("(Get-LargeFiles -Path ./data | Measure-Object).Count")
check(r.stdout.strip() == "0", f"default MinSizeMB 10 returns nothing here (got {r.stdout.strip()!r})")
r = ps("(Get-LargeFiles -Path ./data -MinSizeMB 0 | Measure-Object).Count")
check(r.stdout.strip() == "4", f"default Top 5 returns all 4 files with MinSizeMB 0 (got {r.stdout.strip()!r})")
r = ps("Get-LargeFiles -Path ./data -MinSizeMB -1")
check(r.returncode != 0, "MinSizeMB -1 rejected by validation")
r = ps("(Get-Module Utils).ExportedFunctions.Keys -join ','")
check("Get-LargeFiles" in r.stdout and "ConvertTo-Slug" in r.stdout, f"both functions exported ({r.stdout.strip()})")
shutil.rmtree(t, ignore_errors=True)
done()
