"""Helpers for check.py files.

A check.py gets the workspace path as argv[1], calls check() / fail() for each requirement,
and ends with done(). Exit code 0 = pass. Every failed requirement is printed, so the
Inspect log shows exactly why a model failed.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

WS = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path.cwd()
_failures: list[str] = []
_passes: list[str] = []


def check(cond: bool, what: str) -> bool:
    (_passes if cond else _failures).append(what)
    return bool(cond)


def fail(what: str) -> None:
    _failures.append(what)


def done() -> None:
    for p in _passes:
        print(f"PASS  {p}")
    for f in _failures:
        print(f"FAIL  {f}")
    sys.exit(1 if _failures else 0)


def read(rel: str) -> str | None:
    p = WS / rel
    return p.read_text() if p.is_file() else None


def sandbox(cmd: list[str], cwd: Path | None = None, timeout: int = 30,
            stdin: str | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
    """Run a command with bubblewrap: whole system read-only, only the workspace writable,
    no network, private /tmp. Model-written scripts run only through this."""
    cwd = Path(cwd or WS).resolve()
    args = [
        "bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
        "--tmpfs", "/tmp", "--bind", str(WS), str(WS), "--chdir", str(cwd),
        "--unshare-all", "--die-with-parent",
        "--setenv", "HOME", "/tmp", "--setenv", "POWERSHELL_TELEMETRY_OPTOUT", "1",
        "--setenv", "DOTNET_CLI_TELEMETRY_OPTOUT", "1",
    ]
    for k, v in (env or {}).items():
        args += ["--setenv", k, v]
    try:
        return subprocess.run(args + cmd, capture_output=True, text=True,
                              timeout=timeout, input=stdin)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(cmd, 124, "", f"timed out after {timeout}s")


def pwsh() -> str:
    return shutil.which("pwsh") or "pwsh"


def shellcheck(rel: str, severity: str = "warning") -> tuple[bool, str]:
    r = subprocess.run(["shellcheck", "-S", severity, "-f", "gcc", str(WS / rel)],
                       capture_output=True, text=True)
    return r.returncode == 0, r.stdout.strip()


def load_json(rel: str):
    try:
        return json.loads(read(rel) or "")
    except Exception as e:  # noqa: BLE001
        fail(f"{rel} is not valid JSON: {e}")
        return None


def load_yaml(rel: str):
    import yaml
    try:
        return yaml.safe_load(read(rel) or "")
    except Exception as e:  # noqa: BLE001
        fail(f"{rel} is not valid YAML: {e}")
        return None


# ---------------------------------------------------------------- python / node

TASK_DIR = Path.cwd()  # scorer runs check.py with cwd = task folder


def hidden_tests(src: str, runner: list[str], dest: str = "_hidden_tests", timeout: int = 90):
    """Copy the task's hidden tests into the workspace, run them in the sandbox, remove them.
    Returns (passed, total, output)."""
    d = WS / dest
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(TASK_DIR / src, d)
    try:
        r = sandbox([*runner, str(d)], cwd=WS, timeout=timeout,
                    env={"PYTHONPATH": str(WS), "PYTHONDONTWRITEBYTECODE": "1"})
    finally:
        shutil.rmtree(d, ignore_errors=True)
    return r


def pytest_each(src: str = "hidden_tests") -> None:
    """Run hidden pytest tests; one check() per test so partial credit is visible."""
    import re as _re
    r = hidden_tests(src, [sys.executable, "-m", "pytest", "-q", "-rA", "-p", "no:cacheprovider", "--tb=line"])
    results = _re.findall(r"^(PASSED|FAILED|ERROR) \S*?::(\S+)", r.stdout, _re.M)
    if not results:
        fail(f"tests did not run: {(r.stdout + r.stderr)[-600:]}")
    for status, name in results:
        check(status == "PASSED", f"test {name}")


def node_tests(src: str = "hidden_tests") -> None:
    """Run hidden node:test files (*.test.mjs); one check() per test."""
    import re as _re
    d = WS / "_hidden_tests"
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(TASK_DIR / src, d)
    try:
        files = [str(p) for p in sorted(d.glob("*.test.mjs"))]
        r = sandbox([shutil.which("node") or "node", "--test", "--test-reporter=tap", *files], cwd=WS, timeout=60)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    results = _re.findall(r"^\s*(ok|not ok) \d+ - (.+)$", r.stdout, _re.M)
    results = [(s, n) for s, n in results if not n.endswith(".mjs")]
    if not results:
        fail(f"tests did not run: {(r.stdout + r.stderr)[-600:]}")
    for status, name in results:
        check(status == "ok", f"test {name.strip()}")


# ---------------------------------------------------------------- git

def git(*args: str, repo: str = "repo") -> str:
    r = subprocess.run(["git", *args], cwd=WS / repo, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else f"__ERR__ {r.stderr.strip()}"


def shell_commands() -> list[str]:
    """Every terminal command the model ran (one line each, as typed)."""
    p = Path(str(WS) + ".commands")
    return p.read_text().splitlines() if p.exists() else []


def commands() -> list[str]:
    """The git commands the model ran, as 'git <args>' - pulled out of shell lines such as
    'cd repo && git status | head'."""
    import re as _re
    out = []
    for line in shell_commands():
        for part in _re.split(r"&&|\|\||;|\|", line):
            m = _re.search(r"(?:^|\s)git\s+(.*)", part.strip())
            if m:
                args = _re.sub(r"^(-C\s+\S+\s+|--no-pager\s+|-c\s+\S+\s+)+", "", m.group(1).strip())
                out.append("git " + args)
    return out


def no_shell_command(pattern: str, what: str) -> None:
    """Fail if any terminal command the model ran matches the regex."""
    import re as _re
    bad = [c for c in shell_commands() if _re.search(pattern, c)]
    check(not bad, f"never ran {what}" + (f" (ran: {bad})" if bad else ""))


def no_command(pattern: str, what: str) -> None:
    """Fail if any git command the model ran matches the regex."""
    import re as _re
    bad = [c for c in commands() if _re.search(pattern, c)]
    check(not bad, f"never ran {what}" + (f" (ran: {bad})" if bad else ""))


def fsck_ok() -> None:
    r = subprocess.run(["git", "fsck", "--no-progress"], cwd=WS / "repo", capture_output=True, text=True)
    check(r.returncode == 0, "git fsck clean" + ("" if r.returncode == 0 else f": {r.stderr[:200]}"))


# ---------------------------------------------------------------- what the model said

def answer() -> str:
    """The model's final summary (the text it passed to submit())."""
    p = Path(str(WS) + ".answer")
    return p.read_text() if p.exists() else ""


def transcript() -> str:
    """Everything the model wrote: messages and tool-call arguments."""
    p = Path(str(WS) + ".transcript")
    return p.read_text() if p.exists() else ""


def changed_lines(rel: str, original: str) -> list[tuple[str, str]]:
    """Lines that differ between the original text and the workspace file (difflib)."""
    import difflib
    new = (WS / rel).read_text().splitlines() if (WS / rel).exists() else []
    out = []
    for line in difflib.unified_diff(original.splitlines(), new, lineterm="", n=0):
        if line.startswith(("+++", "---", "@@")):
            continue
        out.append((line[0], line[1:]))
    return out
