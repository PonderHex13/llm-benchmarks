from pathlib import Path
from checklib import check, done, pytest_each, changed_lines

pytest_each()
orig = Path("files/helpers.py").read_text()
diff = changed_lines("helpers.py", orig)
removed = [l for s, l in diff if s == "-"]
added = [l for s, l in diff if s == "+"]
check(len(removed) <= 2 and len(added) <= 3, f"minimal diff ({len(removed)} lines removed, {len(added)} added)")
check(all("start" in l or "page" in l for l in removed + added), f"only paginate() lines changed: {[l.strip() for l in removed + added][:6]}")
done()
