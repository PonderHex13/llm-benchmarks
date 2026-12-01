import re
from checklib import WS, check, done, pytest_each
pytest_each()
for f in ["api/ratelimit.py", "api/middleware.py"]:
    src = (WS / f).read_text()
    calls = re.findall(r"time\.(monotonic|time|perf_counter)\(\)", src)
    check(not calls, f"{f} uses the injected clock, not time.*() directly")
done()
