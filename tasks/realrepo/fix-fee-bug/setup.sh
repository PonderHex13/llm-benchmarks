. "$(dirname "$0")/../_base/unpack.sh"; unpack
# plant the bug: fees left out of the amount spent
python3 - <<'PY'
from pathlib import Path
p = Path("app/calc.py"); t = p.read_text()
t = t.replace('spent = sum(p["quantity"] * p["price"] + p["fee"] for p in purchases)',
              'spent = sum(p["quantity"] * p["price"] for p in purchases)')
p.write_text(t)
# remove the tests that would point straight at it
p = Path("tests/test_calc.py"); t = p.read_text()
i = t.index("    def test_position_includes_fees"); j = t.index("\n\nif __name__")
p.write_text(t[:i].rstrip() + "\n" + t[j:])
p = Path("tests/test_app.py"); t = p.read_text()
t = t.replace('"price": "50", "fee": "1"}', '"price": "50", "fee": "0"}').replace('"50.50", self.client.get("/portfolio").text)  # average with fee', '"50.00", self.client.get("/portfolio").text)')
p.write_text(t)
PY
snapshot
