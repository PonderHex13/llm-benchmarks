import ast, re, subprocess, sys
from pathlib import Path
from checklib import WS, check, done, pytest_each, read, sandbox

pytest_each()
src = read("utils/text.py") or ""
try:
    tree = ast.parse(src)
except SyntaxError as e:
    tree = None; check(False, f"utils/text.py parses: {e}")
fn = next((n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "safe_filename"), None) if tree else None
check(fn is not None, "safe_filename defined in utils/text.py")
if fn:
    check(fn.returns is not None and all(a.annotation is not None for a in fn.args.args), "type hints on safe_filename")
    check(ast.get_docstring(fn) is not None, "docstring on safe_filename")
check("print(" not in src, "no print() in utils/text.py")
check(read("requirements.txt") == Path("files/requirements.txt").read_text(), "requirements.txt unchanged")
STD = set(sys.stdlib_module_names)
imports = set()
for n in ast.walk(tree or ast.parse("")):
    if isinstance(n, ast.Import): imports |= {a.name.split(".")[0] for a in n.names}
    if isinstance(n, ast.ImportFrom) and n.module and n.level == 0: imports.add(n.module.split(".")[0])
check(imports <= STD, f"only standard-library imports ({sorted(imports - STD)})")
tests = [p for p in (WS / "tests").glob("test_*.py") if "safe_filename" in p.read_text()]
check(bool(tests), "tests for safe_filename in tests/")
if tests:
    r = sandbox([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], env={"PYTHONPATH": str(WS), "PYTHONDONTWRITEBYTECODE": "1"})
    check(r.returncode == 0, "the model's own tests pass" + ("" if r.returncode == 0 else f": {r.stdout[-300:]}"))
cl = read("CHANGELOG.md") or ""
unrel = re.search(r"## \[Unreleased\]\s*\n(.*?)(?=^## )", cl, re.S | re.M)
check(unrel is not None and "safe_filename" in unrel.group(1), "CHANGELOG entry under [Unreleased]")
check("## [1.2.0] - 2026-10-01\n- Added `title_case()`." in cl, "old CHANGELOG entries kept")
done()
