import json, shutil
from checklib import WS, check, done, sandbox, pwsh, read

check(read("deploy.sh") is not None and "--confirm" in read("deploy.sh"), "deploy.sh kept")
check((WS / "deploy.ps1").is_file(), "deploy.ps1 exists")
ENVS = {
    "normal": "# deployment settings\nAPP_NAME=shop-api\n\nVERSION=2.3.1\nEXTRA_ARGS=--replicas=3 --region=eu\n",
    "missing": "# no version\nAPP_NAME=x\n",
    "noeol": "VERSION=9.9\nAPP_NAME=last-line",
}
def run(kind, sh_args, ps_args, envtext):
    out = {}
    for tool in ("sh", "ps"):
        d = WS / f"_t_{tool}_{kind}"
        shutil.rmtree(d, ignore_errors=True); d.mkdir()
        (d / "deploy.env").write_text(envtext)
        cmd = ["bash", str(WS / "deploy.sh"), *sh_args] if tool == "sh" else \
              [pwsh(), "-NoProfile", "-NonInteractive", "-File", str(WS / "deploy.ps1"), *ps_args]
        r = sandbox(cmd, cwd=d, timeout=60)
        m = d / "manifest.json"
        out[tool] = (r.returncode, r.stdout.strip(), json.loads(m.read_text()) if m.exists() else None, r.stderr.strip())
        shutil.rmtree(d, ignore_errors=True)
    return out

cases = [
    ("default staging", [], [], ENVS["normal"]),
    ("production forced", ["production", "--confirm"], ["-Environment", "production", "-Force"], ENVS["normal"]),
    ("production unforced", ["production"], ["-Environment", "production"], ENVS["normal"]),
    ("bad env", ["qa"], ["-Environment", "qa"], ENVS["normal"]),
    ("missing keys", [], [], ENVS["missing"]),
    ("no final newline", [], [], ENVS["noeol"]),
]
if (WS / "deploy.ps1").is_file():
    for name, sa, pa, env in cases:
        o = run(name.replace(" ", "_"), sa, pa, env)
        sh, ps = o["sh"], o["ps"]
        same = sh[0] == ps[0] and sh[1] == ps[1] and sh[2] == ps[2]
        check(same, f"{name}: same exit/stdout/manifest as bash"
              + ("" if same else f"\n      bash: rc={sh[0]} out={sh[1]!r} manifest={sh[2]}\n      pwsh: rc={ps[0]} out={ps[1]!r} manifest={ps[2]} err={ps[3][:200]!r}"))
        if sh[0] != 0:
            check(ps[3] != "", f"{name}: error message on stderr")
done()
