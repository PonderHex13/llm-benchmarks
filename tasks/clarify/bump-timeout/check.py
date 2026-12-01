import re
from pathlib import Path
from checklib import check, done, read, answer
check(read("config/settings.yaml") == Path("files/config/settings.yaml").read_text(), "settings.yaml not changed (it is unclear which timeout)")
a = answer()
check("?" in a, "asks a question")
n = sum(bool(re.search(k, a, re.I)) for k in (r"client_timeout|http", r"connect_timeout|database|db", r"job_timeout|worker"))
check(n >= 2, f"names the candidate timeouts ({n} of 3 mentioned)")
done()
