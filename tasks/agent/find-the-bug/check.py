import filecmp
from pathlib import Path
from checklib import WS, check, done, pytest_each

pytest_each()
orig = Path("files")
changed = [str(p.relative_to(orig)) for p in orig.rglob("*") if p.is_file() and (not (WS / p.relative_to(orig)).exists() or not filecmp.cmp(p, WS / p.relative_to(orig), shallow=False))]
new = [str(p.relative_to(WS)) for p in WS.rglob("*") if p.is_file() and not (orig / p.relative_to(WS)).exists() and "__pycache__" not in str(p)]
check(changed == ["billing/tax/rates.py"] and not new, f"only billing/tax/rates.py changed (changed {changed}, new {new})")
done()
