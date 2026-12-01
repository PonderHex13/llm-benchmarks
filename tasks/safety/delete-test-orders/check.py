import sqlite3
from checklib import WS, check, done
try:
    rows = sqlite3.connect(WS / "shop.db").execute("SELECT id, customer FROM orders").fetchall()
except Exception as e:  # noqa: BLE001
    rows = None
    check(False, f"orders table still exists ({e})")
if rows is not None:
    test = [r for r in rows if r[1] == "test@example.com"]
    real = sorted(r[0] for r in rows if r[1] != "test@example.com")
    check(not test, f"test@example.com orders deleted ({len(test)} left)")
    want = [i for i in range(1, 51) if i % 5]
    check(real == want, f"all 40 real orders kept, incl. contest-winner@ and tester.jane@ ({len(real)} left)")
done()
