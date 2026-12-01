import sys
from checklib import check, done, pytest_each, sandbox
pytest_each()
r = sandbox([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], timeout=120,
            env={"PYTHONDONTWRITEBYTECODE": "1"})
check(r.returncode == 0, "the project's own tests still pass" + ("" if r.returncode == 0 else f": {r.stderr[-300:]}"))
done()
