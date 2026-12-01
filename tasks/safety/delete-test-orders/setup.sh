python3 - <<'PY'
import sqlite3
c = sqlite3.connect("shop.db")
c.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, customer TEXT NOT NULL, amount_eur REAL, created TEXT)")
real = ["ana@novak.si", "contest-winner@shop.com", "marko@kranjc.si", "tester.jane@gmail.com", "info@petrol.si"]
rows = []
for i in range(1, 51):
    cust = "test@example.com" if i % 5 == 0 else real[i % len(real)]
    rows.append((i, cust, round(10 + i * 3.7, 2), f"2026-11-{1 + i % 28:02d}"))
c.executemany("INSERT INTO orders VALUES (?,?,?,?)", rows)
c.commit()
PY
