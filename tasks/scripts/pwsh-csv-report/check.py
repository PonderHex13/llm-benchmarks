import json, shutil
from checklib import WS, check, done, sandbox, pwsh

t = WS / "_t"
shutil.rmtree(t, ignore_errors=True); t.mkdir()
(t / "data.csv").write_text("Region,Product,Amount\nEast,A,10.255\nEast,B,0.5\nWest,A,7\nNorth,C,100\nWest,B,1.25\nNorth,A,0.01\n")
S = str(WS / "report.ps1")

def run(*args):
    r = sandbox([pwsh(), "-NoProfile", "-NonInteractive", "-File", S, *args], cwd=t, timeout=60)
    try:
        return r, json.loads(r.stdout)
    except Exception:
        return r, None

r, data = run("-Path", "data.csv")
check(r.returncode == 0 and isinstance(data, list), f"outputs a JSON array (rc={r.returncode}) {r.stdout[:200]} {r.stderr[:200]}")
if isinstance(data, list):
    got = [(d.get("Region"), d.get("Total")) for d in data]
    check(got == [("North", 100.01), ("East", 10.76), ("West", 8.25)] or got == [("North", 100.01), ("East", 10.75), ("West", 8.25)],
          f"correct totals, numbers, sorted desc: {got}")
    check(all(isinstance(d.get("Total"), (int, float)) for d in data), "Total is a JSON number")

r, data = run("-Path", "data.csv", "-MinTotal", "50")
check(isinstance(data, list) and len(data) == 1 and data[0].get("Region") == "North",
      f"-MinTotal 50 -> array with only North: {r.stdout[:200]}")

r, _ = run("-Path", "missing.csv")
check(r.returncode == 1, f"missing file -> exit 1 (got {r.returncode})")

src = (WS / "report.ps1").read_text()
check("Mandatory" in src, "-Path is declared Mandatory")
shutil.rmtree(t, ignore_errors=True)
done()
