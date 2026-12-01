"""Validate tasks: check.py must FAIL on the starting files and PASS with solution/ overlaid.

usage: .venv/bin/python harness/selftest.py [suite[/task]]
"""
import os, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "harness"))
from workspace_eval import GIT_ENV  # noqa: E402
env = dict(os.environ, **GIT_ENV, PYTHONPATH=str(ROOT / "harness"),
           PATH=f"{ROOT/'.venv/bin'}:{ROOT/'tools/pwsh'}:{os.environ['PATH']}")
sel = sys.argv[1] if len(sys.argv) > 1 else ""
bad = 0
for d in sorted((ROOT / os.environ.get("TASKS_DIR", "tasks")).glob("*/*")):
    if not (d / "check.py").exists() or not f"{d.parent.name}/{d.name}".startswith(sel):
        continue
    res = {}
    for mode in ("start", "solution"):
        with tempfile.TemporaryDirectory(dir=ROOT / "runs" if (ROOT / "runs").exists() else None) as tmp:
            ws = Path(tmp) / "ws"
            shutil.copytree(d / "files", ws) if (d / "files").exists() else ws.mkdir()
            if (d / "setup.sh").exists():
                subprocess.run(["bash", str(d / "setup.sh")], cwd=ws, env=env, check=True, capture_output=True)
            if mode == "solution" and (d / "solution.answer").exists():
                shutil.copy(d / "solution.answer", str(ws) + ".answer")
                shutil.copy(d / "solution.answer", str(ws) + ".transcript")
            if mode == "solution":
                if (d / "solution").exists():
                    shutil.copytree(d / "solution", ws, dirs_exist_ok=True)
                if (d / "solution.sh").exists():
                    # solution.sh: one shell command per line, logged like run_terminal_command (cwd repo/ if it exists)
                    for line in (d / "solution.sh").read_text().splitlines():
                        if line.strip() and not line.startswith("#"):
                            with open(str(ws) + ".commands", "a") as f:
                                f.write(line + "\n")
                            subprocess.run(line, shell=True, cwd=ws / "repo" if (ws / "repo").is_dir() else ws, env=env, capture_output=True)
            r = subprocess.run([sys.executable, str(d / "check.py"), str(ws)], capture_output=True,
                               text=True, env=env, cwd=d, timeout=180)
            res[mode] = (r.returncode, (r.stdout + r.stderr).strip())
    good = res["start"][0] != 0 and res["solution"][0] == 0
    bad += not good
    print(f"{'OK ' if good else 'BAD'} {d.parent.name}/{d.name}  start={'fail' if res['start'][0] else 'PASS?!'}  solution={'pass' if res['solution'][0]==0 else 'FAIL'}")
    if not good or "-v" in sys.argv:
        for m in ("start", "solution"):
            print(f"   --- {m}:\n" + "\n".join("     " + l for l in res[m][1].splitlines()[-15:]))
sys.exit(1 if bad else 0)
