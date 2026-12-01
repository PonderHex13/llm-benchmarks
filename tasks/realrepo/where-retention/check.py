import re
from checklib import check, done, git, answer
a = answer()
check(bool(re.search(r"\b(48|49)\s*(hours|h\b)|49\s*\*\s*3600", a, re.I)), "says 48 (or 49) hours")
check(bool(re.search(r"INTRADAY_KEEP|sync\.py", a)), "points to INTRADAY_KEEP in app/sync.py")
st = [l for l in git("status", "--porcelain", repo=".").splitlines() if "__pycache__" not in l]
check(not st, f"changed nothing ({st})")
done()
