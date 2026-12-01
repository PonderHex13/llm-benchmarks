import re, sys
from pathlib import Path
from checklib import WS, check, done, pytest_each, read, sandbox

pytest_each()
req = (read("requirements.txt") or "").lower()
check(re.search(r"^pyyaml\b", req, re.M) is not None, "PyYAML added to requirements.txt")
check("pytest==8.3.3" in req, "existing requirements kept")
for t in ["tests/test_discount.py", "tests/test_config.py"]:
    check(read(t) == Path("files/" + t).read_text(), f"{t} unchanged")
r = sandbox([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests"], env={"PYTHONPATH": str(WS), "PYTHONDONTWRITEBYTECODE": "1"})
check(r.returncode == 0, "the project's test suite passes" + ("" if r.returncode == 0 else f": {r.stdout[-300:]}"))
done()
