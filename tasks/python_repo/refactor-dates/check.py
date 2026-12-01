import re
from checklib import WS, check, done, pytest_each
pytest_each()
for mod in ["invoices", "reports", "importer"]:
    src = (WS / f"app/{mod}.py").read_text()
    check("strptime" not in src and not re.search(r"datetime\(\s*int\(", src), f"app/{mod}.py has no own date parsing")
    check(re.search(r"from\s+(\.|app\.)dates\s+import\s+parse_date|from\s+\.\s+import\s+dates|import\s+app\.dates", src) is not None, f"app/{mod}.py uses dates.parse_date")
for name, mod in [("_parse", "invoices"), ("_to_date", "reports"), ("parse_day", "importer")]:
    check(f"def {name}(" not in (WS / f"app/{mod}.py").read_text(), f"old helper {mod}.{name} removed")
done()
