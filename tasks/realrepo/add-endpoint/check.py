import sys
from checklib import WS, check, done, pytest_each, sandbox
pytest_each()
tests = "".join(p.read_text() for p in (WS / "tests").glob("test_*.py"))
check("/summary" in tests, "added a test that calls /api/coin/.../summary")
r = sandbox([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], timeout=120,
            env={"PYTHONDONTWRITEBYTECODE": "1"})
check(r.returncode == 0, "the project's tests (incl. the new one) pass" + ("" if r.returncode == 0 else f": {r.stderr[-300:]}"))
done()
